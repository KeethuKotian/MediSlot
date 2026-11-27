import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { Clock, Calendar, Plus, Trash2, AlertCircle, CheckCircle2, Save, Sparkles, Check, X } from 'lucide-react';
import { toast } from 'sonner';

interface DayScheduleState {
  day_of_week: number;
  day_name: string;
  is_active: boolean;
  start_time: string;
  end_time: string;
  has_break: boolean;
  break_start: string;
  break_end: string;
}

export const Schedules: React.FC = () => {
  const [doctors, setDoctors] = useState<any[]>([]);
  const [selectedDoctorId, setSelectedDoctorId] = useState('');
  const [schedulesData, setSchedulesData] = useState<any>({ schedules: [], holidays: [], time_off: [] });
  const [isLoading, setIsLoading] = useState(true);
  const [isSavingSchedule, setIsSavingSchedule] = useState(false);

  // Form for holidays
  const [holidayDate, setHolidayDate] = useState('');
  const [holidayName, setHolidayName] = useState('');

  // Form for time off
  const [timeOffStart, setTimeOffStart] = useState('');
  const [timeOffEnd, setTimeOffEnd] = useState('');
  const [timeOffReason, setTimeOffReason] = useState('Personal Leave');

  const daysOfWeek = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

  // Editable weekly schedule state (Monday=0 to Sunday=6)
  const [weeklySchedules, setWeeklySchedules] = useState<DayScheduleState[]>(() =>
    daysOfWeek.map((dayName, idx) => ({
      day_of_week: idx,
      day_name: dayName,
      is_active: idx < 5, // default Mon-Fri
      start_time: '09:00',
      end_time: '18:00',
      has_break: true,
      break_start: '13:00',
      break_end: '14:00',
    }))
  );

  const fetchData = async () => {
    setIsLoading(true);
    try {
      const [docsRes, schedRes] = await Promise.all([
        api.get('/clinic/doctors'),
        api.get('/clinic/schedules', { params: { doctor_id: selectedDoctorId || undefined } })
      ]);
      setDoctors(docsRes.data || []);
      if (!selectedDoctorId && docsRes.data.length > 0) {
        setSelectedDoctorId(docsRes.data[0].id);
      }
      setSchedulesData(schedRes.data || { schedules: [], holidays: [], time_off: [] });
    } catch {
      toast.error('Failed to load clinic schedules');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [selectedDoctorId]);

  // Sync loaded schedule data into interactive editor
  useEffect(() => {
    if (schedulesData && Array.isArray(schedulesData.schedules)) {
      setWeeklySchedules(
        daysOfWeek.map((dayName, idx) => {
          const sched = schedulesData.schedules.find((s: any) => s.day_of_week === idx);
          if (sched) {
            const hasBreak = sched.breaks && sched.breaks.length > 0;
            return {
              day_of_week: idx,
              day_name: dayName,
              is_active: Boolean(sched.is_active),
              start_time: sched.start_time || '09:00',
              end_time: sched.end_time || '18:00',
              has_break: hasBreak,
              break_start: hasBreak ? sched.breaks[0].start_time : '13:00',
              break_end: hasBreak ? sched.breaks[0].end_time : '14:00',
            };
          }
          // Default inactive day (e.g. Saturday or Sunday if not yet configured)
          return {
            day_of_week: idx,
            day_name: dayName,
            is_active: false,
            start_time: '09:00',
            end_time: '18:00',
            has_break: true,
            break_start: '13:00',
            break_end: '14:00',
          };
        })
      );
    }
  }, [schedulesData]);

  const handleDayFieldChange = (dayIndex: number, field: keyof DayScheduleState, value: any) => {
    setWeeklySchedules((prev) =>
      prev.map((day, idx) => (idx === dayIndex ? { ...day, [field]: value } : day))
    );
  };

  const handleToggleDayActive = (dayIndex: number) => {
    setWeeklySchedules((prev) =>
      prev.map((day, idx) => (idx === dayIndex ? { ...day, is_active: !day.is_active } : day))
    );
  };

  const handleQuickPreset = (preset: 'all_week' | 'mon_sat' | 'mon_fri') => {
    setWeeklySchedules((prev) =>
      prev.map((day) => {
        let active = false;
        if (preset === 'all_week') active = true; // Mon-Sun
        else if (preset === 'mon_sat') active = day.day_of_week <= 5; // Mon-Sat
        else if (preset === 'mon_fri') active = day.day_of_week <= 4; // Mon-Fri
        return { ...day, is_active: active };
      })
    );
    toast.info(`Preset applied: ${preset === 'all_week' ? 'All 7 Days (including Sat & Sun)' : preset === 'mon_sat' ? 'Monday - Saturday' : 'Monday - Friday'}`);
  };

  const handleSaveWeeklySchedule = async () => {
    if (!selectedDoctorId) {
      toast.error('Please select a doctor first');
      return;
    }

    // Validate times
    for (const day of weeklySchedules) {
      if (day.is_active) {
        if (day.start_time >= day.end_time) {
          toast.error(`${day.day_name}: Start time must be before end time`);
          return;
        }
        if (day.has_break) {
          if (day.break_start < day.start_time || day.break_end > day.end_time || day.break_start >= day.break_end) {
            toast.error(`${day.day_name}: Break hours must be within working hours`);
            return;
          }
        }
      }
    }

    setIsSavingSchedule(true);
    try {
      const payload = weeklySchedules.map((day) => ({
        doctor_id: selectedDoctorId,
        day_of_week: day.day_of_week,
        start_time: day.start_time,
        end_time: day.end_time,
        is_active: day.is_active,
        breaks: day.is_active && day.has_break ? [{
          start_time: day.break_start,
          end_time: day.break_end,
          description: 'Lunch Break'
        }] : []
      }));

      await api.post('/clinic/schedules', payload);
      toast.success('Doctor schedule updated successfully!');
      fetchData();
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Failed to save schedules';
      toast.error(msg);
    } finally {
      setIsSavingSchedule(false);
    }
  };

  const handleAddHoliday = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!holidayDate || !holidayName) return;
    try {
      await api.post('/clinic/schedules/holidays', {
        holiday_date: holidayDate,
        name: holidayName
      });
      toast.success('Holiday added');
      setHolidayDate('');
      setHolidayName('');
      fetchData();
    } catch {
      toast.error('Failed to add holiday');
    }
  };

  const handleDeleteHoliday = async (id: string) => {
    try {
      await api.delete(`/clinic/schedules/holidays/${id}`);
      toast.success('Holiday deleted');
      fetchData();
    } catch {
      toast.error('Error deleting holiday');
    }
  };

  const handleAddTimeOff = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedDoctorId || !timeOffStart || !timeOffEnd) return;
    try {
      await api.post('/clinic/schedules/time-off', {
        doctor_id: selectedDoctorId,
        start_date: timeOffStart,
        end_date: timeOffEnd,
        reason: timeOffReason
      });
      toast.success('Doctor time-off scheduled');
      setTimeOffStart('');
      setTimeOffEnd('');
      fetchData();
    } catch {
      toast.error('Error scheduling time-off');
    }
  };

  const handleDeleteTimeOff = async (id: string) => {
    try {
      await api.delete(`/clinic/schedules/time-off/${id}`);
      toast.success('Time off removed');
      fetchData();
    } catch {
      toast.error('Error removing time off');
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div>
        <h1 className="text-xl sm:text-2xl font-extrabold text-slate-900 tracking-tight">Schedule & Availability Management</h1>
        <p className="text-xs sm:text-sm text-slate-500 mt-1">
          Configure clinician working days, shifts, lunch breaks, and activate weekends (Saturday/Sunday) on demand.
        </p>
      </div>

      {/* Doctor selector */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <label className="text-xs font-bold text-slate-700 whitespace-nowrap">Select Clinician:</label>
          <select
            value={selectedDoctorId}
            onChange={(e) => setSelectedDoctorId(e.target.value)}
            className="text-xs px-3 py-2 rounded-lg border border-slate-300 bg-white min-w-[220px] font-medium"
          >
            {doctors.map((d) => (
              <option key={d.id} value={d.id}>{d.full_name} ({d.specialization})</option>
            ))}
          </select>
        </div>

        {/* Quick Presets */}
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-[11px] font-semibold text-slate-400">Presets:</span>
          <button
            type="button"
            onClick={() => handleQuickPreset('mon_sat')}
            className="text-[11px] font-bold px-2.5 py-1 rounded-md bg-slate-100 hover:bg-slate-200 text-slate-700 transition"
          >
            Mon-Sat
          </button>
          <button
            type="button"
            onClick={() => handleQuickPreset('all_week')}
            className="text-[11px] font-bold px-2.5 py-1 rounded-md bg-indigo-50 hover:bg-indigo-100 text-indigo-700 border border-indigo-200 transition"
          >
            All 7 Days (Sat+Sun)
          </button>
          <button
            type="button"
            onClick={() => handleQuickPreset('mon_fri')}
            className="text-[11px] font-bold px-2.5 py-1 rounded-md bg-slate-100 hover:bg-slate-200 text-slate-700 transition"
          >
            Mon-Fri Only
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Weekly Shifts (Col 1 & 2) */}
        <div className="lg:col-span-2 bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-3">
            <div>
              <h2 className="text-sm sm:text-base font-bold text-slate-900 flex items-center gap-2">
                <Clock className="w-4 h-4 text-brand-600" />
                <span>Weekly Working Days & Shift Hours</span>
              </h2>
              <p className="text-[11px] text-slate-500 mt-0.5">
                Toggle days ON/OFF. Clinicians can work Saturday and Sunday as needed.
              </p>
            </div>

            <button
              type="button"
              onClick={handleSaveWeeklySchedule}
              disabled={isSavingSchedule}
              className="inline-flex items-center justify-center gap-1.5 px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white text-xs font-bold rounded-xl shadow-xs transition disabled:opacity-50"
            >
              <Save className="w-4 h-4" />
              <span>{isSavingSchedule ? 'Saving...' : 'Save All Shifts'}</span>
            </button>
          </div>

          <div className="space-y-3">
            {weeklySchedules.map((day, idx) => {
              const isWeekend = idx === 5 || idx === 6;
              return (
                <div
                  key={day.day_of_week}
                  className={`p-3.5 rounded-xl border transition-all ${
                    day.is_active
                      ? isWeekend
                        ? 'bg-indigo-50/40 border-indigo-200/90'
                        : 'bg-white border-slate-200 shadow-2xs'
                      : 'bg-slate-50/70 border-slate-200/60 opacity-80'
                  }`}
                >
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    {/* Day Title & Toggle */}
                    <div className="flex items-center gap-3">
                      <button
                        type="button"
                        onClick={() => handleToggleDayActive(idx)}
                        className={`w-9 h-5 rounded-full p-0.5 transition-colors duration-200 ease-in-out focus:outline-none flex items-center ${
                          day.is_active ? 'bg-emerald-600 justify-end' : 'bg-slate-300 justify-start'
                        }`}
                        title={day.is_active ? 'Click to make Off Duty' : 'Click to make Active'}
                      >
                        <span className="w-4 h-4 rounded-full bg-white shadow-xs"></span>
                      </button>

                      <div className="flex items-center gap-2">
                        <span className="text-xs sm:text-sm font-extrabold text-slate-900 w-24">
                          {day.day_name}
                        </span>
                        {day.is_active ? (
                          <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full flex items-center gap-1 ${
                            isWeekend ? 'bg-indigo-100 text-indigo-700' : 'bg-emerald-100 text-emerald-800'
                          }`}>
                            <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
                            {isWeekend ? 'Weekend Active' : 'Working'}
                          </span>
                        ) : (
                          <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-slate-200/80 text-slate-500">
                            Off Duty
                          </span>
                        )}
                      </div>
                    </div>

                    {/* Hours & Breaks (when active) */}
                    {day.is_active ? (
                      <div className="flex flex-wrap items-center gap-3 text-xs">
                        {/* Working Hours */}
                        <div className="flex items-center gap-1.5 bg-slate-50 border border-slate-200/80 rounded-lg px-2 py-1">
                          <span className="text-[10px] font-bold text-slate-500">Shift:</span>
                          <input
                            type="time"
                            value={day.start_time}
                            onChange={(e) => handleDayFieldChange(idx, 'start_time', e.target.value)}
                            className="text-xs font-semibold bg-white border border-slate-200 rounded px-1.5 py-0.5"
                          />
                          <span className="text-slate-400">-</span>
                          <input
                            type="time"
                            value={day.end_time}
                            onChange={(e) => handleDayFieldChange(idx, 'end_time', e.target.value)}
                            className="text-xs font-semibold bg-white border border-slate-200 rounded px-1.5 py-0.5"
                          />
                        </div>

                        {/* Lunch Break */}
                        <div className="flex items-center gap-1.5 bg-slate-50 border border-slate-200/80 rounded-lg px-2 py-1">
                          <label className="flex items-center gap-1 cursor-pointer">
                            <input
                              type="checkbox"
                              checked={day.has_break}
                              onChange={(e) => handleDayFieldChange(idx, 'has_break', e.target.checked)}
                              className="rounded border-slate-300 text-brand-600 focus:ring-brand-500 w-3.5 h-3.5"
                            />
                            <span className="text-[10px] font-bold text-slate-500">Break:</span>
                          </label>
                          {day.has_break && (
                            <>
                              <input
                                type="time"
                                value={day.break_start}
                                onChange={(e) => handleDayFieldChange(idx, 'break_start', e.target.value)}
                                className="text-xs font-semibold bg-white border border-slate-200 rounded px-1.5 py-0.5"
                              />
                              <span className="text-slate-400">-</span>
                              <input
                                type="time"
                                value={day.break_end}
                                onChange={(e) => handleDayFieldChange(idx, 'break_end', e.target.value)}
                                className="text-xs font-semibold bg-white border border-slate-200 rounded px-1.5 py-0.5"
                              />
                            </>
                          )}
                        </div>
                      </div>
                    ) : (
                      <button
                        type="button"
                        onClick={() => handleToggleDayActive(idx)}
                        className="text-[11px] font-bold text-brand-600 hover:text-brand-800 hover:underline flex items-center gap-1"
                      >
                        <Plus className="w-3 h-3" />
                        <span>Enable {day.day_name}</span>
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>

          <div className="pt-2 flex justify-end">
            <button
              type="button"
              onClick={handleSaveWeeklySchedule}
              disabled={isSavingSchedule}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-1.5 px-6 py-2.5 bg-brand-600 hover:bg-brand-700 text-white text-xs font-bold rounded-xl shadow-xs transition disabled:opacity-50"
            >
              <Save className="w-4 h-4" />
              <span>{isSavingSchedule ? 'Saving Changes...' : 'Save Weekly Schedule'}</span>
            </button>
          </div>
        </div>

        {/* Holidays & Time Off (Col 3) */}
        <div className="space-y-6">
          
          {/* Clinic Holidays */}
          <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-3">
            <h3 className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
              <Calendar className="w-4 h-4 text-rose-600" />
              <span>Clinic Holidays</span>
            </h3>

            <form onSubmit={handleAddHoliday} className="space-y-2">
              <input
                type="date"
                required
                value={holidayDate}
                onChange={(e) => setHolidayDate(e.target.value)}
                className="w-full text-xs p-2 rounded-lg border border-slate-300"
              />
              <input
                type="text"
                required
                placeholder="Holiday Name (e.g. Diwali)"
                value={holidayName}
                onChange={(e) => setHolidayName(e.target.value)}
                className="w-full text-xs p-2 rounded-lg border border-slate-300"
              />
              <button
                type="submit"
                className="w-full py-1.5 bg-slate-900 text-white text-xs font-bold rounded-lg hover:bg-slate-800 transition"
              >
                + Add Holiday
              </button>
            </form>

            <div className="space-y-1.5 pt-2 max-h-40 overflow-y-auto">
              {schedulesData.holidays.length === 0 ? (
                <div className="text-[11px] text-slate-400">No holidays scheduled.</div>
              ) : (
                schedulesData.holidays.map((h: any) => (
                  <div key={h.id} className="flex items-center justify-between p-2 bg-slate-50 rounded text-xs border border-slate-100">
                    <div>
                      <div className="font-semibold text-slate-800">{h.name}</div>
                      <div className="text-[10px] text-slate-500">{h.holiday_date}</div>
                    </div>
                    <button onClick={() => handleDeleteHoliday(h.id)} className="text-slate-400 hover:text-rose-600" title="Delete holiday">
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Doctor Time Off */}
          <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-3">
            <h3 className="text-sm font-bold text-slate-900 flex items-center gap-1.5">
              <Clock className="w-4 h-4 text-amber-600" />
              <span>Doctor Planned Leave</span>
            </h3>

            <form onSubmit={handleAddTimeOff} className="space-y-2">
              <div className="grid grid-cols-2 gap-2">
                <input
                  type="date"
                  required
                  value={timeOffStart}
                  onChange={(e) => setTimeOffStart(e.target.value)}
                  className="w-full text-[11px] p-2 rounded-lg border border-slate-300"
                />
                <input
                  type="date"
                  required
                  value={timeOffEnd}
                  onChange={(e) => setTimeOffEnd(e.target.value)}
                  className="w-full text-[11px] p-2 rounded-lg border border-slate-300"
                />
              </div>
              <input
                type="text"
                placeholder="Reason (e.g. Medical Conference)"
                value={timeOffReason}
                onChange={(e) => setTimeOffReason(e.target.value)}
                className="w-full text-xs p-2 rounded-lg border border-slate-300"
              />
              <button
                type="submit"
                className="w-full py-1.5 bg-slate-900 text-white text-xs font-bold rounded-lg hover:bg-slate-800 transition"
              >
                + Schedule Time Off
              </button>
            </form>

            <div className="space-y-1.5 pt-2 max-h-40 overflow-y-auto">
              {schedulesData.time_off.length === 0 ? (
                <div className="text-[11px] text-slate-400">No time-off scheduled.</div>
              ) : (
                schedulesData.time_off.map((t: any) => (
                  <div key={t.id} className="flex items-center justify-between p-2 bg-slate-50 rounded text-xs border border-slate-100">
                    <div>
                      <div className="font-semibold text-slate-800">{t.reason}</div>
                      <div className="text-[10px] text-slate-500">{t.start_date} to {t.end_date}</div>
                    </div>
                    <button onClick={() => handleDeleteTimeOff(t.id)} className="text-slate-400 hover:text-rose-600" title="Delete time-off">
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>

        </div>

      </div>
    </div>
  );
};
