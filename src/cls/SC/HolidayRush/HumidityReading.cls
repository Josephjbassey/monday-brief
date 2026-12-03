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

ClassMethod IngestFromCsv(filePath As %String = "/external/holidayrush/humidity_readings.csv") As %Integer [ Language = python ]
{
    import csv
    import os
    import iris

    if not os.path.isfile(filePath):
        alt = "/usr/irissys/mgr/holidayrush/data/humidity_readings.csv"
        if os.path.isfile(alt):
            filePath = alt

    rows = []
    latest_by_zone = {}
    with open(filePath, "r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            uid = row["reading_id"].strip()
            loc = row["location_id"].strip()
            zone = row["zone_id"].strip()
            ts = row["timestamp"].strip().replace("T", " ")
            if len(ts) == 16:
                ts += ":00"
            rows.append((uid, loc, zone, row["zone_name"].strip(), ts,
                         float(row["relative_humidity_pct"]), float(row["temperature_c"]),
                         float(row["threshold_pct"]), row["source"].strip()))
            key = (loc, zone)
            if key not in latest_by_zone or ts > latest_by_zone[key][0]:
                latest_by_zone[key] = (ts, uid)

    latest_uids = {v[1] for v in latest_by_zone.values()}
    iris.sql.exec("UPDATE SC_HolidayRush.HumidityReading SET isLatest = 0")

    for uid, loc, zone, zname, ts, hum, temp, thresh, src in rows:
        is_latest = 1 if uid in latest_uids else 0
        iris.sql.exec(
            "INSERT OR UPDATE INTO SC_HolidayRush.HumidityReading "
            "(uid, locationId, zoneId, zoneName, readingTimestamp, relativeHumidityPct, temperatureC, thresholdPct, source, isLatest) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            uid, loc, zone, zname, ts, hum, temp, thresh, src, is_latest,
        )
    return len(rows)
}

ClassMethod EvaluateIssues() As %Integer [ Language = python ]
{
    import json
    import iris

    rs = iris.sql.exec(
        "SELECT uid, locationId, zoneId, zoneName, readingTimestamp, relativeHumidityPct, thresholdPct "
        "FROM SC_HolidayRush.HumidityReading WHERE isLatest = 1 AND isBreach = 1"
    )
    raised = 0
    for row in rs:
        uid, loc, zone, zname, ts, hum, thresh = row[0], row[1], row[2], row[3], str(row[4]), float(row[5]), float(row[6])
        issue_uid = f"HUM-ISSUE-{loc}-{zone}"
        desc = f"High humidity in {zname} ({zone}) at {loc}: {hum:.1f}% RH exceeds {thresh:.1f}% threshold."
        data = json.dumps({"uid": uid, "locationId": loc, "zoneId": zone, "zoneName": zname, "timestamp": ts, "humidity": hum, "threshold": thresh})
        iris.sql.exec(
            "INSERT OR UPDATE INTO SC_Data.Issue "
            "(uid, description, severity, urgency, status, triggerType, triggerObjectId, "
            "impactedObjectType, impactedObjectId, issueCategory, source, issueData) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            issue_uid, desc, 1, 1, "open", "KPI", "WarehouseHumidityAlert", "Location", loc, "Humidity", "WarehouseHumidityAlert", data,
        )
        raised += 1
    return raised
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
