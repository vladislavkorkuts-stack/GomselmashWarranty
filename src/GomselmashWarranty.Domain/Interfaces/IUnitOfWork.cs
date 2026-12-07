using GomselmashWarranty.Domain.Entities;

namespace GomselmashWarranty.Domain.Interfaces;

/// <summary>
/// Интерфейс Unit of Work для управления транзакциями и репозиториями.
/// </summary>
public interface IUnitOfWork : IDisposable
{
    IRepository<Company> Companies { get; }
    IRepository<Farm> Farms { get; }
    IRepository<DetailASE> DetailsASE { get; }
    IRepository<RIOEmployee> RIOEmployees { get; }
    IRepository<User> Users { get; }
    IRepository<Request> Requests { get; }
    IRepository<RequestHistory> RequestHistories { get; }

    Task<int> SaveChangesAsync(CancellationToken cancellationToken = default);
    Task BeginTransactionAsync();
    Task CommitTransactionAsync();
    Task RollbackTransactionAsync();
}
