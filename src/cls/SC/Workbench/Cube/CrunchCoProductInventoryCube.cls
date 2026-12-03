Class SC.Workbench.Cube.CrunchCoProductInventoryCube Extends %DeepSee.CubeDefinition [ DependsOn = SC.Data.ProductInventory, ProcedureBlock ]
{

Parameter DOMAIN;

XData Cube [ XMLNamespace = "http://www.intersystems.com/deepsee" ]
{
<cube xmlns="http://www.intersystems.com/deepsee" name="CrunchCoProductInventoryCube" displayName="CrunchCo Product Inventory" disabled="false" abstract="false" sourceClass="SC.Data.ProductInventory" countMeasureName="%COUNT" bucketSize="8" bitmapChunkInMemory="false" precompute="0" disableListingGroups="false">
  <dimension name="Product" disabled="false" hasAll="false" allCaption="All Products" allDisplayName="Product" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="ProductId" disabled="false" sourceProperty="productId" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="2" />
    </hierarchy>
  </dimension>
  <dimension name="Location" disabled="false" hasAll="false" allCaption="All Locations" allDisplayName="Location" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="SiteLocationId" disabled="false" sourceProperty="siteLocationId" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="3" />
    </hierarchy>
  </dimension>
  <dimension name="ExpiryRisk" disabled="false" hasAll="false" allCaption="All Expiry" allDisplayName="ExpiryRisk" type="data" hidden="false" showHierarchies="default">
    <hierarchy name="H1" disabled="false" hidden="false">
      <level name="Bucket" disabled="false" sourceExpression="$S(%source.expirationDate=&quot;&quot;:&quot;Unknown&quot;,$E(%source.expirationDate,1,10)']&quot;2026-12-11&quot;:&quot;Expired&quot;,$E(%source.expirationDate,1,10)']&quot;2027-01-01&quot;:&quot;Within3Weeks&quot;,1:&quot;Good&quot;)" list="false" useDisplayValue="true" useAsFilter="true" hidden="false" factNumber="4" />
    </hierarchy>
  </dimension>
  <measure name="TotalQuantity" disabled="false" sourceProperty="quantity" aggregate="SUM" type="number" hidden="false" searchable="false" />
</cube>
}

}
