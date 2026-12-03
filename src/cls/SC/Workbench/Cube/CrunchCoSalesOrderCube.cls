Class SC.Workbench.Cube.CrunchCoSalesOrderCube Extends %DeepSee.CubeDefinition [ DependsOn = SC.Data.SalesOrder, ProcedureBlock ]
{

Parameter DOMAIN;

XData Cube [ XMLNamespace = "http://www.intersystems.com/deepsee" ]
{
<cube xmlns="http://www.intersystems.com/deepsee" name="CrunchCoSalesOrderCube" displayName="CrunchCo Sales Orders" disabled="false" abstract="false" sourceClass="SC.Data.SalesOrder" countMeasureName="%COUNT" bucketSize="8" bitmapChunkInMemory="false" precompute="0" disableListingGroups="false">
  <dimension name="OrderStatus" disabled="false" hasAll="false" allCaption="All Status" allDisplayName="OrderStatus" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="Status" disabled="false" sourceProperty="orderStatus" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="2" />
    </hierarchy>
  </dimension>
  <dimension name="LateOpenFlag" disabled="false" hasAll="false" allCaption="All Late" allDisplayName="LateOpenFlag" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="IsLateOpen" disabled="false" sourceExpression="$S((%source.orderStatus=&quot;Open&quot;||(%source.orderStatus=&quot;PartialShip&quot;))&amp;&amp;(%source.committedDeliveryDate'=&quot;&quot;)&amp;&amp;(&quot;2026-12-11&quot;]$E(%source.committedDeliveryDate,1,10)):1,1:0)" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="3" />
    </hierarchy>
  </dimension>
  <measure name="TotalOrderValue" disabled="false" sourceProperty="orderValue" aggregate="SUM" type="number" hidden="false" searchable="false" />
</cube>
}

}
