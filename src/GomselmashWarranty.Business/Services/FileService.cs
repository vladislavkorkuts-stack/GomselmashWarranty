using GomselmashWarranty.Domain.Interfaces;
using Microsoft.Extensions.Logging;

namespace GomselmashWarranty.Business.Services;

/// <summary>
/// Сервис работы с прикреплёнными файлами.
/// </summary>
public class FileService : IFileService
{
    private readonly ILogger<FileService> _logger;
    private readonly string _attachmentsDirectory;

    public FileService(ILogger<FileService> logger)
    {
        _logger = logger;
        _attachmentsDirectory = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            "GomselmashWarranty", "Attachments");
        Directory.CreateDirectory(_attachmentsDirectory);
    }

    public string GetAttachmentsDirectory() => _attachmentsDirectory;

    public string GetFullPath(string attachmentPath)
    {
        if (Path.IsPathRooted(attachmentPath))
            return attachmentPath;
        return Path.Combine(_attachmentsDirectory, attachmentPath);
    }

    public bool AttachmentExists(string? attachmentPath)
    {
        if (string.IsNullOrWhiteSpace(attachmentPath))
            return false;
        return File.Exists(GetFullPath(attachmentPath));
    }

    public async Task<string> SaveAttachmentAsync(string sourceFilePath)
    {
        try
        {
            if (string.IsNullOrWhiteSpace(sourceFilePath))
                throw new ArgumentException("Путь к исходному файлу не задан.", nameof(sourceFilePath));

            if (!File.Exists(sourceFilePath))
                throw new FileNotFoundException("Исходный файл не найден.", sourceFilePath);

            Directory.CreateDirectory(_attachmentsDirectory);

            var extension = Path.GetExtension(sourceFilePath);
            var fileName = $"{DateTime.Now:yyyyMMdd_HHmmss}_{Guid.NewGuid():N}{extension}";
            var destinationPath = Path.Combine(_attachmentsDirectory, fileName);

            await using var sourceStream = new FileStream(sourceFilePath, FileMode.Open, FileAccess.Read, FileShare.Read, 4096, true);
            await using var destinationStream = new FileStream(destinationPath, FileMode.Create, FileAccess.Write, FileShare.None, 4096, true);
            await sourceStream.CopyToAsync(destinationStream);

            _logger.LogInformation("Файл вложения сохранён: {FileName}", fileName);
            return fileName;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при сохранении вложения: {SourceFilePath}", sourceFilePath);
            throw;
        }
    }

    public Task DeleteAttachmentAsync(string? attachmentPath)
    {
        try
        {
            if (string.IsNullOrWhiteSpace(attachmentPath))
                return Task.CompletedTask;

            var fullPath = GetFullPath(attachmentPath);
            if (File.Exists(fullPath))
            {
                File.Delete(fullPath);
                _logger.LogInformation("Файл вложения удалён: {AttachmentPath}", attachmentPath);
            }

            return Task.CompletedTask;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Ошибка при удалении вложения: {AttachmentPath}", attachmentPath);
            throw;
        }
    }
}
