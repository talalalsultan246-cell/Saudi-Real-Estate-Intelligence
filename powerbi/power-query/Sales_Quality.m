let
    Source = Csv.Document(File.Contents(pSalesFolder & "/Sales_Quality.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"SourceFile", type text}, {"RawRows", Int64.Type}, {"BlankRows", Int64.Type}, {"WrongPeriodRows", Int64.Type}, {"InvalidPriceRows", Int64.Type}, {"InvalidAreaRows", Int64.Type}, {"FirstDate", type date}, {"LastDate", type date}, {"Decision", type text}}, "en-US")
in
    Typed