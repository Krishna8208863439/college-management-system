import { useState } from 'react';
import { Calendar, Clock, MapPin, Users } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';

export default function TimetablePage() {
  const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];
  const times = ['09:00 AM', '11:00 AM', '02:00 PM', '04:00 PM'];

  // Mock teacher schedule
  const schedule = [
    { day: 'Monday', time: '09:00 AM', subject: 'Data Structures', room: 'CS-201', batch: 'CSE-A' },
    { day: 'Monday', time: '02:00 PM', subject: 'Data Structures Lab', room: 'Lab-02', batch: 'CSE-B' },
    { day: 'Tuesday', time: '11:00 AM', subject: 'Machine Learning', room: 'CS-403', batch: 'CSE-A' },
    { day: 'Wednesday', time: '09:00 AM', subject: 'Data Structures', room: 'CS-201', batch: 'CSE-A' },
    { day: 'Thursday', time: '02:00 PM', subject: 'Machine Learning', room: 'CS-403', batch: 'CSE-A' },
    { day: 'Friday', time: '11:00 AM', subject: 'Algorithms', room: 'CS-301', batch: 'CSE-B' },
  ];

  return (
    <DashboardLayout title="My Lecture Schedule">
      <div className="space-y-6">
        {/* Weekly Grid */}
        <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100 overflow-x-auto">
          <div className="min-w-[800px] grid grid-cols-6 gap-4 text-center">
            {/* Header row */}
            <div className="bg-gray-50 border border-gray-100 rounded-lg p-3 font-semibold text-gray-500 text-xs uppercase flex items-center justify-center">
              Time Slot
            </div>
            {days.map((day) => (
              <div key={day} className="bg-gray-50 border border-gray-100 rounded-lg p-3 font-semibold text-gray-700 text-xs uppercase">
                {day}
              </div>
            ))}

            {/* Time slot rows */}
            {times.map((time) => (
              <>
                <div key={time} className="border border-gray-50 rounded-lg p-4 text-xs font-bold text-primary-600 flex items-center justify-center gap-1">
                  <Clock size={12} />
                  {time}
                </div>
                {days.map((day) => {
                  const slot = schedule.find((s) => s.day === day && s.time === time);
                  return (
                    <div
                      key={`${day}-${time}`}
                      className={`border rounded-lg p-3 text-left space-y-1.5 transition-all ${
                        slot ? 'border-primary-100 bg-primary-50/10 hover:shadow-sm' : 'border-gray-50 bg-gray-50/20'
                      }`}
                    >
                      {slot ? (
                        <>
                          <p className="text-xs font-bold text-gray-800 line-clamp-1">{slot.subject}</p>
                          <div className="flex items-center gap-1 text-[10px] text-gray-400 font-medium">
                            <MapPin size={10} />
                            <span>Room: {slot.room}</span>
                          </div>
                          <div className="flex items-center gap-1 text-[10px] text-gray-400 font-semibold bg-gray-100 w-fit px-1.5 py-0.5 rounded">
                            <Users size={10} />
                            <span>{slot.batch}</span>
                          </div>
                        </>
                      ) : (
                        <p className="text-[10px] text-gray-300 text-center py-4">No Lecture</p>
                      )}
                    </div>
                  );
                })}
              </>
            ))}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
