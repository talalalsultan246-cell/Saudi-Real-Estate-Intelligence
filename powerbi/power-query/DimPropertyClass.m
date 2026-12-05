let
    Source = Csv.Document(File.Contents(pSalesFolder & "/DimPropertyClass.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"ClassKey", type text}, {"ClassLabel", type text}}, "en-US")
in
    Typed