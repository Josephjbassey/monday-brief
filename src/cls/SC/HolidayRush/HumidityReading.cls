Class SC.HolidayRush.HumidityReading Extends (%Persistent, %JSON.Adaptor)
{

Property uid As %String(MAXLEN = 64) [ Required ];

Property locationId As %String(MAXLEN = 64);

Property zoneId As %String(MAXLEN = 64);

Property zoneName As %String(MAXLEN = 128);

Property readingTimestamp As %TimeStamp;

Property relativeHumidityPct As %Numeric(SCALE = 2);

Property temperatureC As %Numeric(SCALE = 2);

Property thresholdPct As %Numeric(SCALE = 2);

Property source As %String(MAXLEN = 128);

Property isLatest As %Boolean [ InitialExpression = 0 ];

Property isBreach As %Boolean [ SqlComputeCode = {Set {*}=({relativeHumidityPct}>{thresholdPct})}, SqlComputeOnChange = (relativeHumidityPct, thresholdPct), SqlComputed ];

Index UidIdx On uid [ IdKey, Unique ];

ClassMethod UpsertReadings(rowsJson As %String) As %Integer [ Language = python ]
{
    import json
    import iris

    rows = json.loads(rowsJson)
    parsed = []
    latest_by_zone = {}
    for row in rows:
        uid = row["reading_id"].strip()
        loc = row["location_id"].strip()
        zone = row["zone_id"].strip()
        ts = row["timestamp"].strip().replace("T", " ")
        if len(ts) == 16:
            ts += ":00"
        parsed.append((uid, loc, zone, row["zone_name"].strip(), ts,
                       float(row["relative_humidity_pct"]), float(row["temperature_c"]),
                       float(row["threshold_pct"]), row["source"].strip()))
        key = (loc, zone)
        if key not in latest_by_zone or ts > latest_by_zone[key][0]:
            latest_by_zone[key] = (ts, uid)

    latest_uids = {v[1] for v in latest_by_zone.values()}
    iris.sql.exec("UPDATE SC_HolidayRush.HumidityReading SET isLatest = 0")

    for uid, loc, zone, zname, ts, hum, temp, thresh, src in parsed:
        is_latest = 1 if uid in latest_uids else 0
        iris.sql.exec(
            "INSERT OR UPDATE INTO SC_HolidayRush.HumidityReading "
            "(uid, locationId, zoneId, zoneName, readingTimestamp, relativeHumidityPct, temperatureC, thresholdPct, source, isLatest) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            uid, loc, zone, zname, ts, hum, temp, thresh, src, is_latest,
        )
    return len(parsed)
}

ClassMethod IngestFromUrl(url As %String) As %Integer [ Language = python ]
{
    import json
    import urllib.request
    import iris

    with urllib.request.urlopen(url, timeout=15) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    rows = payload.get("readings", payload)
    return iris.cls("SC.HolidayRush.HumidityReading").UpsertReadings(json.dumps(rows))
}

ClassMethod IngestFromCsv(filePath As %String = "/external/holidayrush/humidity_readings.csv") As %Integer [ Language = python ]
{
    import csv
    import json
    import os
    import iris

    if not os.path.isfile(filePath):
        alt = "/usr/irissys/mgr/holidayrush/data/humidity_readings.csv"
        if os.path.isfile(alt):
            filePath = alt

    with open(filePath, "r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return iris.cls("SC.HolidayRush.HumidityReading").UpsertReadings(json.dumps(rows))
}

ClassMethod EvaluateIssues(scoUser As %String = "SuperUser", scoPassword As %String = "", baseUrl As %String = "http://localhost:52773/api/SC/scdata/v1/issues") As %Integer [ Language = python ]
{
    import base64
    import json
    import os
    import urllib.error
    import urllib.request
    import iris

    user = scoUser or os.environ.get("SCO_USER", "SuperUser")
    pwd = scoPassword or os.environ.get("SCO_PASSWORD", "")
    headers = {"Content-Type": "application/json"}
    if pwd:
        token = base64.b64encode(f"{user}:{pwd}".encode("utf-8")).decode("ascii")
        headers["Authorization"] = f"Basic {token}"

    rs = iris.sql.exec(
        "SELECT uid, locationId, zoneId, zoneName, readingTimestamp, relativeHumidityPct, thresholdPct "
        "FROM SC_HolidayRush.HumidityReading WHERE isLatest = 1 AND isBreach = 1"
    )
    created = 0
    for row in rs:
        uid, loc, zone, zname, ts, hum, thresh = row[0], row[1], row[2], row[3], str(row[4]), float(row[5]), float(row[6])
        issue_uid = f"HUM-ISSUE-{loc}-{zone}-{ts[:10]}"

        # Idempotent check: never reopen an issue Sam already closed.
        existing = list(iris.sql.exec("SELECT status FROM SC_Data.Issue WHERE uid = ?", issue_uid))
        if existing:
            continue

        desc = f"High humidity in {zname} ({zone}) at {loc}: {hum:.1f}% RH exceeds {thresh:.1f}% threshold."
        body = {
            "uid": issue_uid,
            "description": desc,
            "severity": 1,
            "urgency": 1,
            "status": "open",
            "triggerType": "KPI",
            "triggerObjectId": "WarehouseHumidityAlert",
            "impactedObjectType": "Location",
            "impactedObjectId": loc,
            "issueCategory": "Humidity",
            "source": "WarehouseHumidityAlert",
            "issueData": json.dumps({"uid": uid, "locationId": loc, "zoneId": zone, "zoneName": zname, "timestamp": ts, "humidity": hum, "threshold": thresh}),
        }
        req = urllib.request.Request(baseUrl, data=json.dumps(body).encode("utf-8"), headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                if resp.status in (200, 201):
                    created += 1
        except urllib.error.HTTPError as exc:
            if exc.code == 409:
                continue
            raise
    return created
}

Storage Default
{
<Data name="HumidityReadingDefaultData">
<Value name="1">
<Value>%%CLASSNAME</Value>
</Value>
<Value name="2">
<Value>locationId</Value>
</Value>
<Value name="3">
<Value>zoneId</Value>
</Value>
<Value name="4">
<Value>zoneName</Value>
</Value>
<Value name="5">
<Value>readingTimestamp</Value>
</Value>
<Value name="6">
<Value>relativeHumidityPct</Value>
</Value>
<Value name="7">
<Value>temperatureC</Value>
</Value>
<Value name="8">
<Value>thresholdPct</Value>
</Value>
<Value name="9">
<Value>source</Value>
</Value>
<Value name="10">
<Value>isLatest</Value>
</Value>
</Data>
<DataLocation>^SC.Holiday7A25.HumidityReaE20CD</DataLocation>
<DefaultData>HumidityReadingDefaultData</DefaultData>
<IdLocation>^SC.Holiday7A25.HumidityReaE20CD</IdLocation>
<IndexLocation>^SC.Holiday7A25.HumidityReaE20CI</IndexLocation>
<StreamLocation>^SC.Holiday7A25.HumidityReaE20CS</StreamLocation>
<Type>%Storage.Persistent</Type>
}

}
