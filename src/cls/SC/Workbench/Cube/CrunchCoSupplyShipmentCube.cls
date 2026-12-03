Class SC.Workbench.Cube.CrunchCoSupplyShipmentCube Extends %DeepSee.CubeDefinition [ DependsOn = SC.Data.SupplyShipment, ProcedureBlock ]
{

Parameter DOMAIN;

XData Cube [ XMLNamespace = "http://www.intersystems.com/deepsee" ]
{
<cube xmlns="http://www.intersystems.com/deepsee" name="CrunchCoSupplyShipmentCube" displayName="CrunchCo Supply Shipments" disabled="false" abstract="false" sourceClass="SC.Data.SupplyShipment" countMeasureName="%COUNT" bucketSize="8" bitmapChunkInMemory="false" precompute="0" disableListingGroups="false">
  <dimension name="Supplier" disabled="false" hasAll="false" allCaption="All Suppliers" allDisplayName="Supplier" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="SupplierId" disabled="false" sourceProperty="supplierId" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="2" />
    </hierarchy>
  </dimension>
  <dimension name="Status" disabled="false" hasAll="false" allCaption="All Status" allDisplayName="Status" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="Status" disabled="false" sourceProperty="status" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="3" />
    </hierarchy>
  </dimension>
  <dimension name="OnTimeFlag" disabled="false" hasAll="false" allCaption="All OnTime" allDisplayName="OnTimeFlag" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="OnTimeFlag" disabled="false" sourceExpression="$S(%source.status=&quot;Delivered&quot;&amp;&amp;(%source.deliveredDateTime'=&quot;&quot;)&amp;&amp;(%source.committedTimeOfArrival'=&quot;&quot;)&amp;&amp;(%source.committedTimeOfArrival]%source.deliveredDateTime||(%source.deliveredDateTime=%source.committedTimeOfArrival)):1,%source.status=&quot;Delivered&quot;:0,%source.status=&quot;Shipped&quot;&amp;&amp;(%source.committedTimeOfArrival'=&quot;&quot;)&amp;&amp;(&quot;2026-12-11&quot;]$E(%source.committedTimeOfArrival,1,10)):0,1:&quot;N/A&quot;)" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="4" />
    </hierarchy>
  </dimension>
  <dimension name="EvalScope" disabled="false" hasAll="false" allCaption="All Eval" allDisplayName="EvalScope" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="InScope" disabled="false" sourceExpression="$S(%source.status=&quot;Delivered&quot;:1,%source.status=&quot;Shipped&quot;&amp;&amp;(%source.committedTimeOfArrival'=&quot;&quot;)&amp;&amp;(&quot;2026-12-11&quot;]$E(%source.committedTimeOfArrival,1,10)):1,1:0)" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="5" />
    </hierarchy>
  </dimension>
</cube>
}

}
