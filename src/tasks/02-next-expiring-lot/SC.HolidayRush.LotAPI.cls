Class SC.HolidayRush.LotAPI Extends %CSP.REST
{

Parameter HandleCorsRequest = 1;

Parameter CONTENTTYPE = "application/json";

XData UrlMap [ XMLNamespace = "http://www.intersystems.com/urlmap" ]
{
<Routes>
  <Route Url="/health" Method="GET" Call="Health" />
  <Route Url="/lot/:productId" Method="GET" Call="GetNextExpiringLot" />
</Routes>
}

ClassMethod Health() As %Status
{
    Set %response.ContentType = "application/json"
    Write "{""status"":""ok"",""service"":""holidayrush-lot-api""}"
    Return $$$OK
}

ClassMethod GetNextExpiringLot(productId As %String) As %Status
{
    Set locationId = $Get(%request.Data("locationId", 1))
    Set jsonText = ..NextLotJson(productId, locationId)
    Set obj = ##class(%DynamicObject).%FromJSON(jsonText)
    If 'obj.found {
        Set %response.Status = "404 Not Found"
    }
    Set %response.ContentType = "application/json"
    Write jsonText
    Return $$$OK
}

ClassMethod NextLotJson(productId As %String, locationId As %String = "") As %String [ Language = python ]
{
    import json
    import sys

    pkg_root = "/external/holidayrush/python"
    if pkg_root not in sys.path:
        sys.path.insert(0, pkg_root)

    from next_expiring_lot.iris_adapter import get_next_expiring_lot_payload

    loc = str(locationId).strip() or None
    payload = get_next_expiring_lot_payload(str(productId), location_id=loc)
    return json.dumps(payload)
}

}
