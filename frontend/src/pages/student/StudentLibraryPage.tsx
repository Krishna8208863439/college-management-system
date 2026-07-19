import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Library, Search, BookOpen, Clock, AlertTriangle, BookMarked } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import { libraryService } from '@/services/api';
import toast from 'react-hot-toast';

export default function StudentLibraryPage() {
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('all');

  const { data: books } = useQuery({
    queryKey: ['library-books', search, category],
    queryFn: () => libraryService.searchBooks(search, category === 'all' ? undefined : category).then((r) => r.data),
  });

  const mockBooks = [
    { id: '1', isbn: '978-0262033848', title: 'Introduction to Algorithms', author: 'Thomas H. Cormen', category: 'CS', available_copies: 3 },
    { id: '2', isbn: '978-0134685991', title: 'Effective Java', author: 'Joshua Bloch', category: 'CS', available_copies: 2 },
    { id: '3', isbn: '978-1491950357', title: 'Python Data Science Handbook', author: 'Jake VanderPlas', category: 'CS', available_copies: 0 },
    { id: '4', isbn: '978-0596517748', title: 'JavaScript: The Good Parts', author: 'Douglas Crockford', category: 'CS', available_copies: 4 },
  ];

  const mockHistory = [
    { id: 'h-1', title: 'The C Programming Language', isbn: '978-0131103627', issued_date: '2024-07-01', due_date: '2024-07-15', status: 'issued', late_fee: 10 },
    { id: 'h-2', title: 'Effective Java', isbn: '978-0134685991', issued_date: '2024-06-10', due_date: '2024-06-24', status: 'returned', late_fee: 0 },
  ];

  const bookList = books?.items ?? mockBooks;
  const filteredBooks = bookList.filter((b: any) =>
    b.title.toLowerCase().includes(search.toLowerCase()) ||
    b.author.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <DashboardLayout title="College Library & Catalog">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Left: Book search and catalog */}
        <div className="lg:col-span-2 space-y-5">
          <div className="flex items-center gap-3">
            <div className="relative flex-1">
              <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search catalog by title, author, or ISBN..."
                className="w-full rounded-lg border border-gray-200 py-2 pl-9 pr-4 text-sm focus:border-primary-400 focus:outline-none"
              />
            </div>
            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="rounded-lg border border-gray-200 py-2 px-3 text-sm text-gray-600 focus:outline-none bg-white"
            >
              <option value="all">All Fields</option>
              <option value="CS">Computer Science</option>
              <option value="ECE">Electronics</option>
              <option value="Math">Mathematics</option>
            </select>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            {filteredBooks.map((b: any) => (
              <div key={b.id} className="rounded-xl bg-white p-5 shadow-card border border-gray-100 flex flex-col justify-between hover:shadow-md transition-shadow">
                <div className="space-y-1">
                  <div className="flex justify-between items-center text-[10px] text-gray-400 font-bold font-mono">
                    <span>ISBN: {b.isbn}</span>
                    <span className="bg-gray-100 px-1.5 py-0.5 rounded font-semibold">{b.category}</span>
                  </div>
                  <h4 className="text-sm font-bold text-gray-800 mt-2">{b.title}</h4>
                  <p className="text-xs text-gray-500">By {b.author}</p>
                </div>
                
                <div className="border-t border-gray-50 mt-5 pt-4 flex items-center justify-between text-xs">
                  <span className={`font-semibold ${b.available_copies > 0 ? 'text-green-600' : 'text-red-500'}`}>
                    {b.available_copies > 0 ? `✅ ${b.available_copies} Copies Available` : '❌ Out of Stock'}
                  </span>
                  <button
                    disabled={b.available_copies === 0}
                    onClick={() => toast.success(`Borrow request submitted for: ${b.title}`)}
                    className="flex items-center gap-1 rounded bg-primary-600 px-3 py-1.5 font-semibold text-white hover:bg-primary-700 disabled:bg-gray-100 disabled:text-gray-400 transition-colors"
                  >
                    <BookMarked size={12} />
                    Borrow
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Right: Issued books history */}
        <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100 h-fit space-y-4 lg:col-span-1">
          <h3 className="text-sm font-bold text-gray-800 flex items-center gap-2 border-b border-gray-50 pb-3">
            <Clock size={18} className="text-primary-500" />
            My Book Loans
          </h3>

          <div className="space-y-4">
            {mockHistory.map((item) => (
              <div key={item.id} className="space-y-2 border-b border-gray-50 pb-4 last:border-0 last:pb-0">
                <div className="flex justify-between items-start">
                  <p className="text-xs font-bold text-gray-800 line-clamp-1 flex-1 pr-2">{item.title}</p>
                  <span className={`rounded-full px-2 py-0.5 text-[9px] font-bold uppercase ${
                    item.status === 'issued' ? 'bg-amber-100 text-amber-700 animate-pulse' : 'bg-gray-100 text-gray-600'
                  }`}>
                    {item.status}
                  </span>
                </div>
                <div className="flex justify-between text-[10px] text-gray-400">
                  <span>Issued: {item.issued_date}</span>
                  <span>Due: {item.due_date}</span>
                </div>

                {item.late_fee > 0 && (
                  <div className="flex items-center gap-1 bg-red-50 px-2 py-1 rounded text-red-600 text-[10px] font-bold">
                    <AlertTriangle size={12} />
                    Outstanding Fine: ₹{item.late_fee}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
