Class SC.Workbench.Cube.CrunchCoHumidityCube Extends %DeepSee.CubeDefinition [ DependsOn = SC.HolidayRush.HumidityReading, ProcedureBlock ]
{

Parameter DOMAIN;

XData Cube [ XMLNamespace = "http://www.intersystems.com/deepsee" ]
{
<cube xmlns="http://www.intersystems.com/deepsee" name="CrunchCoHumidityCube" displayName="CrunchCo Warehouse Humidity" disabled="false" abstract="false" sourceClass="SC.HolidayRush.HumidityReading" countMeasureName="%COUNT" bucketSize="8" bitmapChunkInMemory="false" precompute="0" disableListingGroups="false">
  <dimension name="Location" disabled="false" hasAll="false" allCaption="All Locations" allDisplayName="Location" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="LocationId" disabled="false" sourceProperty="locationId" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="2" />
    </hierarchy>
  </dimension>
  <dimension name="Zone" disabled="false" hasAll="false" allCaption="All Zones" allDisplayName="Zone" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="ZoneId" disabled="false" sourceProperty="zoneId" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="3" />
    </hierarchy>
  </dimension>
  <dimension name="BreachFlag" disabled="false" hasAll="false" allCaption="All Readings" allDisplayName="BreachFlag" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="IsBreach" disabled="false" sourceExpression="$S(%source.relativeHumidityPct>%source.thresholdPct:1,1:0)" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="4" />
    </hierarchy>
  </dimension>
  <dimension name="LatestFlag" disabled="false" hasAll="false" allCaption="All Latest" allDisplayName="LatestFlag" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="IsLatest" disabled="false" sourceExpression="$S(%source.isLatest:1,1:0)" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="5" />
    </hierarchy>
  </dimension>
  <measure name="MaxHumidityPct" disabled="false" sourceProperty="relativeHumidityPct" aggregate="MAX" type="number" hidden="false" searchable="false" />
  <measure name="AvgHumidityPct" disabled="false" sourceProperty="relativeHumidityPct" aggregate="AVG" type="number" hidden="false" searchable="false" />
</cube>
}

}
