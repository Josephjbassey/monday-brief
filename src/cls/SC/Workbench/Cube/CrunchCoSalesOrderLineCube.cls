Class SC.Workbench.Cube.CrunchCoSalesOrderLineCube Extends %DeepSee.CubeDefinition [ DependsOn = SC.Data.SalesOrderLine, ProcedureBlock ]
{

Parameter DOMAIN;

XData Cube [ XMLNamespace = "http://www.intersystems.com/deepsee" ]
{
<cube xmlns="http://www.intersystems.com/deepsee" name="CrunchCoSalesOrderLineCube" displayName="CrunchCo Sales Order Lines" disabled="false" abstract="false" sourceClass="SC.Data.SalesOrderLine" countMeasureName="%COUNT" bucketSize="8" bitmapChunkInMemory="false" precompute="0" disableListingGroups="false">
  <dimension name="Product" disabled="false" hasAll="false" allCaption="All Products" allDisplayName="Product" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="ProductId" disabled="false" sourceProperty="productId" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="2" />
    </hierarchy>
  </dimension>
  <measure name="TotalValue" disabled="false" sourceProperty="value" aggregate="SUM" type="number" hidden="false" searchable="false" />
  <measure name="TotalQuantity" disabled="false" sourceProperty="quantity" aggregate="SUM" type="number" hidden="false" searchable="false" />
</cube>
}

}
