import { useState } from 'react';
import { Calendar, Clock, MapPin, UserCircle } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';

export default function StudentTimetablePage() {
  const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];
  const times = ['09:00 AM', '11:00 AM', '02:00 PM', '04:00 PM'];

  // Mock Student schedule (e.g. B.Tech Semester 4)
  const schedule = [
    { day: 'Monday', time: '09:00 AM', subject: 'Data Structures', teacher: 'Dr. Anand Kumar', room: 'CS-201' },
    { day: 'Monday', time: '11:00 AM', subject: 'Operating Systems', teacher: 'Prof. Leela Nair', room: 'CS-301' },
    { day: 'Tuesday', time: '11:00 AM', subject: 'Machine Learning', teacher: 'Dr. Mohan Das', room: 'CS-403' },
    { day: 'Tuesday', time: '02:00 PM', subject: 'Database Lab', teacher: 'Dr. Rajesh Patel', room: 'Lab-02' },
    { day: 'Wednesday', time: '09:00 AM', subject: 'Data Structures', teacher: 'Dr. Anand Kumar', room: 'CS-201' },
    { day: 'Wednesday', time: '11:00 AM', subject: 'Operating Systems', teacher: 'Prof. Leela Nair', room: 'CS-301' },
    { day: 'Thursday', time: '02:00 PM', subject: 'Machine Learning', teacher: 'Dr. Mohan Das', room: 'CS-403' },
    { day: 'Friday', time: '11:00 AM', subject: 'Software Engg', teacher: 'Dr. Anand Kumar', room: 'CS-202' },
  ];

  return (
    <DashboardLayout title="My Class Schedule">
      <div className="space-y-6">
        <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100 overflow-x-auto">
          <div className="min-w-[800px] grid grid-cols-6 gap-4 text-center">
            {/* Header row */}
            <div className="bg-gray-50 border border-gray-100 rounded-lg p-3 font-semibold text-gray-500 text-xs uppercase flex items-center justify-center">
              Class Hours
            </div>
            {days.map((day) => (
              <div key={day} className="bg-gray-50 border border-gray-100 rounded-lg p-3 font-semibold text-gray-700 text-xs uppercase">
                {day}
              </div>
            ))}

            {/* Timetable Rows */}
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
                          <div className="flex items-center gap-1 text-[10px] text-gray-400 font-semibold">
                            <UserCircle size={10} />
                            <span className="truncate">{slot.teacher}</span>
                          </div>
                          <div className="flex items-center gap-1 text-[10px] text-gray-400 font-medium">
                            <MapPin size={10} />
                            <span>Room: {slot.room}</span>
                          </div>
                        </>
                      ) : (
                        <p className="text-[10px] text-gray-300 text-center py-4">No Class</p>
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
