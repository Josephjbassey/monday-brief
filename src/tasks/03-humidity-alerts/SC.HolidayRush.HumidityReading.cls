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

Property isBreach As %Boolean [ SqlComputeCode = {Set {*}=({relativeHumidityPct}>{thresholdPct})}, SqlComputed ];

Index UidIdx On uid [ IdKey, Unique ];

ClassMethod IngestFromCsv(filePath As %String) As %Integer [ Language = python ]
{
    import csv
    import iris

    count = 0
    with open(filePath, "r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            uid = row["reading_id"].strip()
            ts = row["timestamp"].strip().replace("T", " ")
            if len(ts) == 16:
                ts += ":00"
            iris.sql.exec(
                "INSERT OR UPDATE INTO SC_HolidayRush.HumidityReading "
                "(uid, locationId, zoneId, zoneName, readingTimestamp, relativeHumidityPct, temperatureC, thresholdPct, source) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                uid,
                row["location_id"].strip(),
                row["zone_id"].strip(),
                row["zone_name"].strip(),
                ts,
                float(row["relative_humidity_pct"]),
                float(row["temperature_c"]),
                float(row["threshold_pct"]),
                row["source"].strip(),
            )
            count += 1
    return count
}

ClassMethod EvaluateIssues() As %Integer [ Language = python ]
{
    import json
    import iris

    rs = iris.sql.exec(
        "SELECT uid, locationId, zoneId, zoneName, readingTimestamp, relativeHumidityPct, thresholdPct "
        "FROM SC_HolidayRush.HumidityReading ORDER BY readingTimestamp ASC"
    )
    latest = {}
    for row in rs:
        latest[(row[1], row[2])] = {
            "uid": row[0],
            "locationId": row[1],
            "zoneId": row[2],
            "zoneName": row[3],
            "timestamp": str(row[4]),
            "humidity": float(row[5]),
            "threshold": float(row[6]),
        }

    raised = 0
    for (loc, zone), r in latest.items():
        if r["humidity"] <= r["threshold"]:
            continue
        issue_uid = f"HUM-ISSUE-{loc}-{zone}"
        desc = (
            f"High humidity in {r['zoneName']} ({zone}) at {loc}: "
            f"{r['humidity']:.1f}% RH exceeds {r['threshold']:.1f}% threshold."
        )
        data = json.dumps(r)
        iris.sql.exec(
            "INSERT OR UPDATE INTO SC_Data.Issue "
            "(uid, description, severity, urgency, status, triggerType, triggerObjectId, "
            "impactedObjectType, impactedObjectId, issueCategory, source, issueData) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            issue_uid,
            desc,
            1,
            1,
            "open",
            "KPI",
            "WarehouseHumidityAlert",
            "Location",
            loc,
            "Humidity",
            "WarehouseHumidityAlert",
            data,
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
</Data>
<DataLocation>^SC.Holiday7A25.HumidityReaE20CD</DataLocation>
<DefaultData>HumidityReadingDefaultData</DefaultData>
<IdLocation>^SC.Holiday7A25.HumidityReaE20CD</IdLocation>
<IndexLocation>^SC.Holiday7A25.HumidityReaE20CI</IndexLocation>
<StreamLocation>^SC.Holiday7A25.HumidityReaE20CS</StreamLocation>
<Type>%Storage.Persistent</Type>
}

}
