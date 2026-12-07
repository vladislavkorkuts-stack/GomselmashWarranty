using DocumentFormat.OpenXml;
using DocumentFormat.OpenXml.Packaging;
using DocumentFormat.OpenXml.Wordprocessing;
using GomselmashWarranty.Domain.Enums;
using GomselmashWarranty.Domain.Interfaces;
using Microsoft.Extensions.Logging;
using A = DocumentFormat.OpenXml.Drawing;
using DW = DocumentFormat.OpenXml.Drawing.Wordprocessing;
using PIC = DocumentFormat.OpenXml.Drawing.Pictures;

namespace GomselmashWarranty.Business.Services;

/// <summary>
/// Сервис формирования отчётов Word.
/// </summary>
public class WordReportService
{
    private readonly IRequestService _requestService;
    private readonly ILogger<WordReportService> _logger;

    public WordReportService(IRequestService requestService, ILogger<WordReportService> logger)
    {
        _requestService = requestService;
        _logger = logger;
    }

    public async Task<string> GenerateRequestWordAsync(int requestId, string outputPath)
    {
        try
        {
            var request = await _requestService.GetByIdWithDetailsAsync(requestId);
            if (request == null)
                throw new InvalidOperationException($"Заявка с Id={requestId} не найдена.");

            var directory = Path.GetDirectoryName(outputPath);
            if (!string.IsNullOrWhiteSpace(directory))
                Directory.CreateDirectory(directory);

            if (File.Exists(outputPath))
                File.Delete(outputPath);

            using (var wordDocument = WordprocessingDocument.Create(outputPath, WordprocessingDocumentType.Document))
            {
                var mainPart = wordDocument.AddMainDocumentPart();
                mainPart.Document = new Document();
                var body = mainPart.Document.AppendChild(new Body());

                // Настройка страницы
                var sectionProps = new SectionProperties();
                var pageSize = new PageSize { Width = 11906, Height = 16838 }; // A4
                var pageMargin = new PageMargin
                {
                    Top = 1134,    // 2 см
                    Bottom = 1134,
                    Left = 1701,   // 3 см
                    Right = 850,   // 1.5 см
                    Header = 567,
                    Footer = 567
                };
                sectionProps.Append(pageSize);
                sectionProps.Append(pageMargin);

                // Нижний колонтитул с датой формирования и нумерацией страниц
                AddFooter(mainPart, sectionProps);

                // Заголовок
                body.AppendChild(CreateParagraph("ОАО \"Гомсельмаш\"", bold: true, fontSize: "32", justification: JustificationValues.Center, spacingAfter: "120"));
                body.AppendChild(CreateParagraph("Заявка на гарантийное обслуживание", bold: true, fontSize: "32", justification: JustificationValues.Center, spacingAfter: "240"));
                body.AppendChild(CreateParagraph($"№ {request.RequestNumber}", bold: true, fontSize: "28", justification: JustificationValues.Center, spacingAfter: "360"));

                // Таблица данных заявки
                var table = CreateDataTable(request);
                body.AppendChild(table);

                body.AppendChild(CreateParagraph("", spacingAfter: "240"));

                // Подписи
                body.AppendChild(CreateParagraph("Подписи:", bold: true, fontSize: "28", spacingAfter: "200"));
                body.AppendChild(CreateSignatureTable(request));

                body.AppendChild(CreateParagraph("", spacingAfter: "240"));
                body.AppendChild(CreateParagraph("М.П.", bold: true, fontSize: "28", justification: JustificationValues.Left, spacingAfter: "120"));

                body.Append(sectionProps);
                mainPart.Document.Save();
            }

            _logger.LogInformation("Сформирован Word-отчёт по заявке {RequestNumber}: {Path}", request.RequestNumber, outputPath);
            return outputPath;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при формировании Word-отчёта для заявки Id={RequestId}", requestId);
            throw;
        }
    }


    private static void AddFooter(MainDocumentPart mainPart, SectionProperties sectionProps)
    {
        var footerPart = mainPart.AddNewPart<FooterPart>();
        var footer = new Footer();

        var paragraph = new Paragraph();
        var paragraphProperties = new ParagraphProperties(
            new Justification { Val = JustificationValues.Center });

        paragraph.Append(paragraphProperties);

        // Дата формирования
        paragraph.Append(CreateRun($"Дата формирования: {DateTime.Now:dd.MM.yyyy HH:mm}    ", "24"));
        paragraph.Append(CreateRun("Страница ", "24"));

        // Номер страницы (PAGE field)
        var pageFieldBegin = new Run(new FieldChar { FieldCharType = FieldCharValues.Begin });
        var pageFieldCode = new Run(new FieldCode(" PAGE ") { Space = SpaceProcessingModeValues.Preserve });
        var pageFieldEnd = new Run(new FieldChar { FieldCharType = FieldCharValues.End });
        paragraph.Append(pageFieldBegin, pageFieldCode, pageFieldEnd);

        paragraph.Append(CreateRun(" из ", "24"));

        // Всего страниц (NUMPAGES field)
        var totalFieldBegin = new Run(new FieldChar { FieldCharType = FieldCharValues.Begin });
        var totalFieldCode = new Run(new FieldCode(" NUMPAGES ") { Space = SpaceProcessingModeValues.Preserve });
        var totalFieldEnd = new Run(new FieldChar { FieldCharType = FieldCharValues.End });
        paragraph.Append(totalFieldBegin, totalFieldCode, totalFieldEnd);

        footer.Append(paragraph);
        footerPart.Footer = footer;

        var footerReference = new FooterReference
        {
            Type = HeaderFooterValues.Default,
            Id = mainPart.GetIdOfPart(footerPart)
        };
        sectionProps.Append(footerReference);
    }

    private static Table CreateDataTable(Domain.Entities.Request request)
    {
        var table = new Table();

        var tableProperties = new TableProperties(
            new TableWidth { Width = "5000", Type = TableWidthUnitValues.Pct },
            new TableBorders(
                new TopBorder { Val = BorderValues.Single, Size = 4 },
                new BottomBorder { Val = BorderValues.Single, Size = 4 },
                new LeftBorder { Val = BorderValues.Single, Size = 4 },
                new RightBorder { Val = BorderValues.Single, Size = 4 },
                new InsideHorizontalBorder { Val = BorderValues.Single, Size = 4 },
                new InsideVerticalBorder { Val = BorderValues.Single, Size = 4 }
            ),
            new TableLayout { Type = TableLayoutValues.Fixed }
        );
        table.AppendChild(tableProperties);

        // Ширины колонок
        var grid = new TableGrid(
            new GridColumn { Width = "2800" },
            new GridColumn { Width = "6200" });
        table.AppendChild(grid);

        AddRow(table, "Номер заявки", request.RequestNumber);
        AddRow(table, "Дата неисправности", request.FailureDate.ToString("dd.MM.yyyy"));
        AddRow(table, "Дата регистрации", request.RegistrationDate.ToString("dd.MM.yyyy"));
        AddRow(table, "Хозяйство", request.Farm?.Name ?? "-");
        AddRow(table, "Компания", request.Company?.Name ?? "-");
        AddRow(table, "Деталь АСЕ", $"{request.DetailASE?.Code} — {request.DetailASE?.Name}");
        AddRow(table, "Сотрудник РИО", request.RIOEmployee?.FullName ?? "-");
        AddRow(table, "Зарегистрировал", request.RegisteredBy?.FullName ?? "-");
        AddRow(table, "Описание неисправности", request.FailureDescription);
        AddRow(table, "Дата устранения", request.EliminationDate?.ToString("dd.MM.yyyy") ?? "—");
        AddRow(table, "Статус", request.Status.ToDisplayName());
        AddRow(table, "Причина отклонения", string.IsNullOrWhiteSpace(request.RejectionReason) ? "—" : request.RejectionReason);
        AddRow(table, "Примечания", string.IsNullOrWhiteSpace(request.Notes) ? "—" : request.Notes);

        return table;
    }

    private static void AddRow(Table table, string label, string value)
    {
        var row = new TableRow();

        var labelCell = new TableCell(
            new TableCellProperties(
                new TableCellWidth { Width = "2800", Type = TableWidthUnitValues.Dxa },
                new Shading { Val = ShadingPatternValues.Clear, Fill = "F2F2F2" }),
            CreateParagraph(label, bold: true, fontSize: "28", spacingAfter: "0"));
        labelCell.Append(new TableCellProperties(new TableCellVerticalAlignment { Val = TableVerticalAlignmentValues.Center }));

        var valueCell = new TableCell(
            new TableCellProperties(
                new TableCellWidth { Width = "6200", Type = TableWidthUnitValues.Dxa }),
            CreateParagraph(value, bold: false, fontSize: "28", spacingAfter: "0"));
        valueCell.Append(new TableCellProperties(new TableCellVerticalAlignment { Val = TableVerticalAlignmentValues.Center }));

        row.Append(labelCell, valueCell);
        table.Append(row);
    }

    private static Table CreateSignatureTable(Domain.Entities.Request request)
    {
        var table = new Table();
        table.AppendChild(new TableProperties(
            new TableWidth { Width = "5000", Type = TableWidthUnitValues.Pct },
            new TableBorders(
                new TopBorder { Val = BorderValues.None },
                new BottomBorder { Val = BorderValues.None },
                new LeftBorder { Val = BorderValues.None },
                new RightBorder { Val = BorderValues.None },
                new InsideHorizontalBorder { Val = BorderValues.None },
                new InsideVerticalBorder { Val = BorderValues.None }
            )));

        table.AppendChild(new TableGrid(
            new GridColumn { Width = "4500" },
            new GridColumn { Width = "4500" }));

        var row1 = new TableRow();
        row1.Append(
            CreateBorderlessCell("Представитель ОАО \"Гомсельмаш\":", bold: true),
            CreateBorderlessCell("Представитель хозяйства/компании:", bold: true));
        table.Append(row1);

        var row2 = new TableRow();
        row2.Append(
            CreateBorderlessCell($"ФИО: {request.RIOEmployee?.FullName ?? "________________________"}", bold: false),
            CreateBorderlessCell($"ФИО: {request.Farm?.ContactPerson ?? "________________________"}", bold: false));
        table.Append(row2);

        var row3 = new TableRow();
        row3.Append(
            CreateBorderlessCell("Подпись: ________________________", bold: false),
            CreateBorderlessCell("Подпись: ________________________", bold: false));
        table.Append(row3);

        var row4 = new TableRow();
        row4.Append(
            CreateBorderlessCell($"Дата: {DateTime.Now:dd.MM.yyyy}", bold: false),
            CreateBorderlessCell("Дата: \"____\" __________ 20____ г.", bold: false));
        table.Append(row4);

        return table;
    }

    private static TableCell CreateBorderlessCell(string text, bool bold)
    {
        return new TableCell(
            new TableCellProperties(
                new TableCellWidth { Width = "4500", Type = TableWidthUnitValues.Dxa },
                new TableCellBorders(
                    new TopBorder { Val = BorderValues.None },
                    new BottomBorder { Val = BorderValues.None },
                    new LeftBorder { Val = BorderValues.None },
                    new RightBorder { Val = BorderValues.None })),
            CreateParagraph(text, bold: bold, fontSize: "28", spacingAfter: "120"));
    }

    private static Paragraph CreateParagraph(string text, bool bold = false, string fontSize = "28",
        JustificationValues? justification = null, string spacingAfter = "120")
    {
        var paragraph = new Paragraph();
        var paragraphProperties = new ParagraphProperties();

        if (justification.HasValue)
            paragraphProperties.Append(new Justification { Val = justification.Value });

        paragraphProperties.Append(new SpacingBetweenLines { After = spacingAfter, Line = "360", LineRule = LineSpacingRuleValues.Auto });
        paragraph.Append(paragraphProperties);
        paragraph.Append(CreateRun(text, fontSize, bold));
        return paragraph;
    }

    private static Run CreateRun(string text, string fontSize = "28", bool bold = false)
    {
        var run = new Run();
        var runProperties = new RunProperties(
            new RunFonts { Ascii = "Times New Roman", HighAnsi = "Times New Roman", ComplexScript = "Times New Roman" },
            new FontSize { Val = fontSize },
            new FontSizeComplexScript { Val = fontSize });

        if (bold)
            runProperties.Append(new Bold(), new BoldComplexScript());

        run.Append(runProperties);
        run.Append(new Text(text) { Space = SpaceProcessingModeValues.Preserve });
        return run;
    }
}
