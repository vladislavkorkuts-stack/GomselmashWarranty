namespace GomselmashWarranty.Domain.Interfaces;

/// <summary>
/// Интерфейс сервиса резервного копирования базы данных.
/// </summary>
public interface IBackupService
{
    /// <summary>Создаёт резервную копию базы данных в указанной папке.</summary>
    Task<string> CreateBackupAsync(string destinationFolder);
}
