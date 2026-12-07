namespace GomselmashWarranty.Domain.Interfaces;

/// <summary>
/// Интерфейс сервиса работы с прикреплёнными файлами.
/// </summary>
public interface IFileService
{
    /// <summary>Сохраняет файл вложения и возвращает относительный путь.</summary>
    Task<string> SaveAttachmentAsync(string sourceFilePath);

    /// <summary>Удаляет файл вложения.</summary>
    Task DeleteAttachmentAsync(string? attachmentPath);

    /// <summary>Возвращает полный путь к файлу вложения.</summary>
    string GetFullPath(string attachmentPath);

    /// <summary>Проверяет существование файла вложения.</summary>
    bool AttachmentExists(string? attachmentPath);

    /// <summary>Возвращает каталог вложений.</summary>
    string GetAttachmentsDirectory();
}
