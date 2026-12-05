let
    Source = Csv.Document(File.Contents(pSalesFolder & "/DimLocation.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"LocationKey", type text}, {"Region", type text}, {"City", type text}, {"District", type text}, {"RegionEN", type text}, {"MapLocation", type text}}, "en-US")
    ,RemovedKey = Table.RemoveColumns(Typed,{"LocationKey"}),
    Clean = Table.TransformColumns(RemovedKey,{{"Region",each if _=null then "" else Text.Trim(_),type text},{"City",each if _=null then "" else Text.Trim(_),type text},{"District",each if _=null then "" else Text.Trim(_),type text}}),
    RebuiltKey = Table.AddColumn(Clean,"LocationKey",each Text.Combine({[Region],[City],[District]}, "|"),type text)
in
    RebuiltKey