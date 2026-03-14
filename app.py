import React, { useState, useEffect, useMemo } from 'react';
import { initializeApp } from 'firebase/app';
import { getFirestore, collection, query, orderBy, onSnapshot } from 'firebase/firestore';
import { getAuth, signOut } from 'firebase/auth';
import { format, isWithinInterval, parseISO } from 'date-fns';

// 1. Firebase Config (Replace these with your actual keys from Firebase Console)
const firebaseConfig = {
  apiKey: "YOUR_API_KEY",
  authDomain: "YOUR_PROJECT_ID.firebaseapp.com",
  projectId: "YOUR_PROJECT_ID",
  storageBucket: "YOUR_PROJECT_ID.appspot.com",
  messagingSenderId: "YOUR_SENDER_ID",
  appId: "YOUR_APP_ID"
};

const app = initializeApp(firebaseConfig);
const db = getFirestore(app);
const auth = getAuth(app);

// 2. Main App Component
export default function App() {
  const [expenses, setExpenses] = useState<any[]>([]);
  const [dateRange, setDateRange] = useState({ start: '', end: '' });

  useEffect(() => {
    const q = query(collection(db, 'expenses'), orderBy('date', 'desc'));
    return onSnapshot(q, (snapshot) => {
      setExpenses(snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() })));
    });
  }, []);

  const metrics = useMemo(() => {
    let filtered = expenses;
    if (dateRange.start && dateRange.end) {
      filtered = expenses.filter(e => {
        const d = e.date?.toDate ? e.date.toDate() : new Date();
        return isWithinInterval(d, { start: parseISO(dateRange.start), end: parseISO(dateRange.end) });
      });
    }
    const inflow = filtered.filter(e => e.type === 'Inflow').reduce((s, e) => s + (e.amountMYR || 0), 0);
    const outflow = filtered.filter(e => e.type === 'Outflow').reduce((s, e) => s + (e.amountMYR || 0), 0);
    return { inflow, outflow, filtered };
  }, [expenses, dateRange]);

  return (
    <div className="min-h-screen bg-zinc-50 p-6">
      <h1 className="text-xl font-black mb-4">PAUL'S PRESTIGE</h1>
      
      {/* Dashboard Stats */}
      <div className="grid grid-cols-2 gap-4 mb-6">
        <div className="bg-white p-4 rounded-xl border">
          <p className="text-[10px] font-bold">TOTAL OUTFLOW</p>
          <p className="text-lg font-bold text-rose-600">RM {metrics.outflow.toLocaleString()}</p>
        </div>
        <div className="bg-white p-4 rounded-xl border">
          <p className="text-[10px] font-bold">BALANCE</p>
          <p className="text-lg font-bold">RM {(metrics.inflow - metrics.outflow).toLocaleString()}</p>
        </div>
      </div>

      {/* Expense List */}
      <table className="w-full text-xs bg-white rounded-xl border">
        <thead>
          <tr className="border-b"><th className="p-3 text-left">Date</th><th className="p-3 text-right">Amount</th></tr>
        </thead>
        <tbody>
          {metrics.filtered.map(e => (
            <tr key={e.id} className="border-b">
              <td className="p-3">{format(e.date.toDate(), 'MMM dd')}</td>
              <td className="p-3 text-right">RM {e.amountMYR.toFixed(2)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
