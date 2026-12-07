from contextlib import closing
from base64 import b64encode
from datetime import date, timedelta
import http.client
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from model import SERVICES, Conflict, assess, connect, dashboard, normalize, save_job, save_traffic, stopping, validate_settings
from server import create_server


def settings():
    return validate_settings({
        "models": {k:{"ceiling":2500,"expected":500,"high":-150} for k in SERVICES},
        "periods":[{"id":"P1","start":"2026-11-30","end":"2026-12-13","excluded_dates":["2026-12-01"]}],
    })


def job(**kwargs):
    return {
        "reference":"ABR-0123456789","service":"battery-boost","municipality":"Mississauga",
        "stage":"completed","tax":"added","dispatch":"10:45","day":"2026-12-07",
        "eligible":True,"scope_honoured":True,"pilot":True,"quote_accepted":True,
        "revision":"0","processing":"2.00","labour":"18","fuel":"3","vehicle":"4","equipment":"0.50","other":"1",
        "quoted":"45.20","collected":"45.20","tax_paid":"5.20","approach_km":"4.20","total_km":"9.30",
        "travel_min":"24","onsite_min":"12",**kwargs,
    }


class PilotTests(unittest.TestCase):
    @patch("model.local_day",return_value="2026-12-07")
    def test_specialist_quote_and_source_are_separate_from_roadside_pilot(self,_today):
        with tempfile.TemporaryDirectory() as folder, closing(connect(Path(folder)/"test.sqlite")) as db:
            with self.assertRaisesRegex(ValueError, "outside the roadside pilot"):
                normalize(job(service="flatbed-towing"),settings())
            record = normalize(job(service="flatbed-towing", pilot=False, source="referral", labour="72"),settings())
            save_job(db,record)
            report = dashboard(db,settings(),"2026-12-07","2026-12-07","flatbed-towing","all")
            self.assertEqual(report["totals"]["negative"],1)
            self.assertIn("Negative contribution",report["jobs"][0]["flags"])
            self.assertIsNone(report["jobs"][0]["advertised_start"])
            self.assertEqual(next(row for row in report["sources"] if row["key"] == "referral")["accepted"],1)

    @patch("model.local_day",return_value="2026-12-07")
    def test_actual_economics_quote_and_unknown_tax(self,_today):
        row=assess(normalize(job(),settings()),settings())
        self.assertEqual((row["cost"],row["revenue"],row["profit"]),(2850,4000,1150))
        self.assertIn("Cost ceiling exceeded",row["flags"])
        row=assess(normalize(job(tax="unverified",tax_paid=""),settings()),settings())
        self.assertIsNone(row["revenue"])
        self.assertIsNone(row["profit"])
        self.assertIn("Receipt tax unverified",row["flags"])
        with self.assertRaises(ValueError):
            normalize(job(phone="5555555555"),settings())
        with self.assertRaises(ValueError):
            normalize(job(total_km="3.10"),settings())

    @patch("model.local_day",return_value="2026-12-07")
    def test_storage_deduplication_filters_and_stop_rules(self,_today):
        with tempfile.TemporaryDirectory() as folder, closing(connect(Path(folder)/"test.sqlite")) as db:
            one=normalize(job(),settings())
            save_job(db,one)
            with self.assertRaises(Conflict):
                save_job(db,one)
            save_job(db,normalize(job(revision="1"),settings()))
            save_job(db,normalize(job(reference="ABR-1123456789",approach_km="5.25",onsite_min="24",labour="40"),settings()))
            save_job(db,normalize(job(reference="ABR-2123456789",stage="enquiry",pilot=False),settings()))
            save_traffic(db,{"day":"2026-12-07","views":"10","phone":"3","sms":"1"})
            save_traffic(db,{"day":"2026-12-07","views":"12","phone":"4","sms":"2"})
            report=dashboard(db,settings(),"2026-12-07","2026-12-07","battery-boost","all")
            self.assertEqual((report["totals"]["enquiries"],report["totals"]["completed"],report["traffic"]["views"]),(3,2,12))
            self.assertEqual(report["totals"]["negative"],1)
            self.assertEqual(report["services"][0]["margin"],1.2)
            self.assertEqual(report["periods"][1]["completed"],2)
            self.assertIn("Approach exceeds five road km",next(x["flags"] for x in report["jobs"] if x["reference"]=="ABR-1123456789"))
            self.assertEqual(report["stopping"][0]["state"],"Owner review")
            self.assertIn("Two or more qualifying jobs exceeded the cost ceiling",report["stopping"][0]["reasons"])
            self.assertEqual(dashboard(db,settings(),"2026-12-02","2026-12-06","car-lockout","P1")["stopping"],report["stopping"])

    @patch("model.local_day",return_value="2026-12-07")
    def test_public_holiday_hours_duration_and_job_limit(self,_today):
        with self.assertRaises(ValueError):
            validate_settings({**settings(),"periods":[{"id":"P1","start":"2026-12-01","end":"2026-12-15","excluded_dates":[]}]})
        for fields in ({"day":"2026-12-01"},{"day":"2026-12-06"},{"dispatch":"16:00"},{"municipality":"Toronto"},{"scope_honoured":False}):
            row=assess(normalize(job(**fields),settings()),settings())
            self.assertIn("Offer scope could not be verified or honoured",row["flags"])
        rows=[assess(normalize(job(),settings()),settings()) for _ in range(20)]
        self.assertIn("20 completed jobs reached",stopping(rows,settings())[0]["reasons"])

    @patch("model.local_day",return_value="2026-12-07")
    def test_http_requires_auth_and_same_origin_for_every_mutation(self,_today):
        with tempfile.TemporaryDirectory() as folder:
            password="temporary-test-password"
            server=create_server(0,settings(),Path(folder),password)
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            auth="Basic "+b64encode(("dispatch:"+password).encode()).decode()
            def request(method,path,body=None,headers=None):
                with closing(http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=3)) as conn:
                    conn.request(method,path,body,headers or {})
                    response=conn.getresponse()
                    return response.status, response.read(), dict(response.getheaders())
            try:
                for path in ("/","/pilot.js","/pilot.css","/internal/setup","/internal/dashboard"):
                    status,_,headers=request("GET",path)
                    self.assertEqual(status,401)
                    self.assertEqual(headers["X-Robots-Tag"],"noindex, nofollow, noarchive")
                self.assertEqual(request("GET","/",headers={"Authorization":auth,"Host":"unexpected.example"})[0],403)
                status,body,_=request("GET","/internal/setup",headers={"Authorization":auth})
                self.assertEqual(status,200)
                token=json.loads(body)["token"]
                headers={"Authorization":auth,"Content-Type":"application/json","X-ABR-Token":token}
                self.assertEqual(request("POST","/internal/jobs",json.dumps(job()),headers)[0],403)
                headers["Origin"]="http://"+server.host
                self.assertEqual(request("POST","/internal/jobs",json.dumps(job()),headers)[0],200)
                self.assertEqual(request("POST","/internal/jobs",json.dumps(job()),headers)[0],409)
                self.assertEqual(request("GET","/pilot.sqlite3",headers=headers)[0],404)
                status,body,_=request("GET","/internal/dashboard?start=2026-12-07&end=2026-12-07&service=all&period=all",headers=headers)
                self.assertEqual(status,200)
                self.assertEqual(json.loads(body)["totals"]["completed"],1)
            finally:
                server.shutdown()
                thread.join()
                server.server_close()


if __name__=="__main__":
    unittest.main()
