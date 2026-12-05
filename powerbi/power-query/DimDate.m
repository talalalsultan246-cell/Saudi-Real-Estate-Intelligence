// Query name: DimDate. Load to model; mark Date as the date column.
let
    Dates = List.Dates(#date(2020, 1, 1), Duration.Days(#date(2026, 3, 31) - #date(2020, 1, 1)) + 1,
        #duration(1, 0, 0, 0)),
    Base = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),
    Typed = Table.TransformColumnTypes(Base, {{"Date", type date}}),
    Year = Table.AddColumn(Typed, "Year", each Date.Year([Date]), Int64.Type),
    Quarter = Table.AddColumn(Year, "Quarter", each "Q" & Text.From(Date.QuarterOfYear([Date])), type text),
    Month = Table.AddColumn(Quarter, "MonthNumber", each Date.Month([Date]), Int64.Type),
    MonthName = Table.AddColumn(Month, "MonthName", each Date.ToText([Date], "MMMM", "en-US"), type text),
    MonthStart = Table.AddColumn(MonthName, "MonthStart", each Date.StartOfMonth([Date]), type date),
    YearMonth = Table.AddColumn(MonthStart, "YearMonth", each Date.ToText([Date], "yyyy-MM", "en-US"), type text),
    YearQuarter = Table.AddColumn(YearMonth, "YearQuarter", each Text.From([Year]) & "-" & [Quarter], type text),
    YearQuarterSort = Table.AddColumn(YearQuarter, "YearQuarterSort", each [Year] * 10 + Date.QuarterOfYear([Date]), Int64.Type),
    Gap = Table.AddColumn(YearQuarterSort, "SourceGap", each false, type logical)
in
    Gap