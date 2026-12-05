let
    Bytes = Binary.Decompress(File.Contents(pSalesFolder & "/Sales_Cleaned.csv.gz"), Compression.GZip),
    CSV = Csv.Document(Bytes, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(CSV, [PromoteAllScalars=true]),
    RegionMapped = Table.AddColumn(Headers, "Region_Normalized_Checked", each let Original = [المنطقة], Clean = if Original = null then null else Text.Trim(Original) in if Clean = "منطقة الشرقية" then "المنطقة الشرقية" else if Clean = "منطقة المدينة المنوره" then "منطقة المدينة المنورة" else if Clean = "منطقة مكة المكرمه" then "منطقة مكة المكرمة" else Clean, type nullable text),
    RegionMismatches = Table.SelectRows(RegionMapped, each [Region_Normalized_Checked] <> [Region_Normalized] or ([Region_Normalized_Checked] = null) <> ([Region_Normalized] = null)),
    Checked = if Table.RowCount(RegionMismatches) = 0 then RegionMapped else error "Region standardization mismatch: review source values before loading.",
    RemoveExistingRegion = Table.RemoveColumns(Checked, {"Region_Normalized"}),
    ReplaceRegion = Table.RenameColumns(RemoveExistingRegion, {{"Region_Normalized_Checked", "Region_Normalized"}}),
    Selected = Table.SelectColumns(ReplaceRegion, {"الرقم المرجعي للصفقة","تاريخ الصفقة ميلادي","Region_Normalized","المدينة","المدينة / الحي","تصنيف العقار","السعر","Area_Valid","عدد العقارات","Source.Name","DQ_Price_Area_Outlier"}),
    Renamed = Table.RenameColumns(Selected, {{"الرقم المرجعي للصفقة","Reference"},{"تاريخ الصفقة ميلادي","TransactionDate"},{"Region_Normalized","Region"},{"المدينة","City"},{"المدينة / الحي","DistrictRaw"},{"تصنيف العقار","ClassKey"},{"السعر","PriceSAR"},{"Area_Valid","AreaSqm"},{"عدد العقارات","PropertyCount"},{"Source.Name","SourceFile"},{"DQ_Price_Area_Outlier","OutlierFlag"}}),
    Blanks = Table.ReplaceValue(Renamed, "", null, Replacer.ReplaceValue, {"AreaSqm"}),
    Typed = Table.TransformColumnTypes(Blanks, {{"Reference",type text},{"TransactionDate",type date},{"Region",type text},{"City",type text},{"DistrictRaw",type text},{"ClassKey",type text},{"PriceSAR",type number},{"AreaSqm",type number},{"PropertyCount",Int64.Type},{"SourceFile",type text},{"OutlierFlag",Int64.Type}}, "en-US"),
    Trim = Table.TransformColumns(Typed, {{"Region",each if _=null then "" else Text.Trim(_),type text},{"City",each if _=null then "" else Text.Trim(_),type text},{"Reference",Text.Trim,type text},{"ClassKey",each if _ = null or Text.Trim(_) = "" then "Unknown" else Text.Trim(_),type text}}),
    District = Table.AddColumn(Trim,"District",each let d=if [DistrictRaw]=null then "" else Text.Trim([DistrictRaw]) in if Text.Contains(d,"/") then Text.Trim(Text.AfterDelimiter(d,"/")) else d,type text),
    Location = Table.AddColumn(District,"LocationKey",each Text.Combine({[Region],[City],[District]}, "|"),type text),
    Rate = Table.AddColumn(Location,"PricePerSqm",each if [AreaSqm]=null or [AreaSqm]<=0 then null else [PriceSAR]/[AreaSqm],type nullable number),
    Review = Table.AddColumn(Rate,"ReviewGroup",each if [PricePerSqm]=null then "Invalid or missing area" else if [OutlierFlag]=1 then "Source flagged outlier" else "Standard",type text),
    Final = Table.SelectColumns(Review,{"Reference","TransactionDate","LocationKey","ClassKey","PriceSAR","AreaSqm","PricePerSqm","PropertyCount","SourceFile","ReviewGroup","OutlierFlag"}),
    GregorianDisplay = Table.AddColumn(Final, "TransactionDateDisplay", each Date.ToText(Date.From([TransactionDate]), [Format="yyyy-MM-dd", Culture="en-US"]), type text)
in
    GregorianDisplay