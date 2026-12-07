using GomselmashWarranty.DataAccess.Data;
using GomselmashWarranty.Domain.Entities;
using GomselmashWarranty.Domain.Interfaces;
using Microsoft.EntityFrameworkCore.Storage;

namespace GomselmashWarranty.DataAccess.Repositories;

/// <summary>
/// Реализация Unit of Work.
/// </summary>
public class UnitOfWork : IUnitOfWork
{
    private readonly ApplicationDbContext _context;
    private IDbContextTransaction? _transaction;
    private bool _disposed;

    private IRepository<Company>? _companies;
    private IRepository<Farm>? _farms;
    private IRepository<DetailASE>? _detailsASE;
    private IRepository<RIOEmployee>? _rioEmployees;
    private IRepository<User>? _users;
    private IRepository<Request>? _requests;
    private IRepository<RequestHistory>? _requestHistories;

    public UnitOfWork(ApplicationDbContext context)
    {
        _context = context;
    }

    public IRepository<Company> Companies =>
        _companies ??= new GenericRepository<Company>(_context);

    public IRepository<Farm> Farms =>
        _farms ??= new GenericRepository<Farm>(_context);

    public IRepository<DetailASE> DetailsASE =>
        _detailsASE ??= new GenericRepository<DetailASE>(_context);

    public IRepository<RIOEmployee> RIOEmployees =>
        _rioEmployees ??= new GenericRepository<RIOEmployee>(_context);

    public IRepository<User> Users =>
        _users ??= new GenericRepository<User>(_context);

    public IRepository<Request> Requests =>
        _requests ??= new GenericRepository<Request>(_context);

    public IRepository<RequestHistory> RequestHistories =>
        _requestHistories ??= new GenericRepository<RequestHistory>(_context);

    public async Task<int> SaveChangesAsync(CancellationToken cancellationToken = default)
    {
        return await _context.SaveChangesAsync(cancellationToken);
    }

    public async Task BeginTransactionAsync()
    {
        _transaction ??= await _context.Database.BeginTransactionAsync();
    }

    public async Task CommitTransactionAsync()
    {
        if (_transaction != null)
        {
            await _transaction.CommitAsync();
            await _transaction.DisposeAsync();
            _transaction = null;
        }
    }

    public async Task RollbackTransactionAsync()
    {
        if (_transaction != null)
        {
            await _transaction.RollbackAsync();
            await _transaction.DisposeAsync();
            _transaction = null;
        }
    }

    public void Dispose()
    {
        Dispose(true);
        GC.SuppressFinalize(this);
    }

    protected virtual void Dispose(bool disposing)
    {
        if (!_disposed && disposing)
        {
            _transaction?.Dispose();
            _context.Dispose();
        }

        _disposed = true;
    }
}
