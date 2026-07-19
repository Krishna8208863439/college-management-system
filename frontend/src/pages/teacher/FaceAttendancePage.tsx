/**
 * Real-time Face Recognition Attendance page.
 * Streams webcam frames via WebSocket to the backend for recognition.
 */
import { useState, useRef, useEffect, useCallback } from 'react';
import Webcam from 'react-webcam';
import { Camera, StopCircle, CheckCircle, AlertCircle, Users, Zap } from 'lucide-react';
import toast from 'react-hot-toast';
import DashboardLayout from '@/components/layout/DashboardLayout';

interface RecognizedFace {
  student_id: string;
  confidence: number;
  bbox: number[];
  name?: string;
}

interface RecognitionResult {
  recognized: RecognizedFace[];
  newly_marked: RecognizedFace[];
  unknown: number;
  total_faces: number;
  processing_ms: number;
}

export default function FaceAttendancePage() {
  const webcamRef = useRef<Webcam>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const intervalRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const [sessionId, setSessionId] = useState('');
  const [isActive, setIsActive] = useState(false);
  const [markedStudents, setMarkedStudents] = useState<Map<string, RecognizedFace>>(new Map());
  const [lastResult, setLastResult] = useState<RecognitionResult | null>(null);
  const [fps, setFps] = useState(0);
  const [frameCount, setFrameCount] = useState(0);
  const fpsTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const WS_URL = (import.meta.env.VITE_WS_URL || 'ws://localhost:8000') + '/api/v1';

  const connectWebSocket = useCallback((sid: string) => {
    const ws = new WebSocket(`${WS_URL}/attendance/face/live/${sid}`);

    ws.onopen = () => {
      toast.success('Face recognition stream connected.');
    };

    ws.onmessage = (event) => {
      try {
        const data: RecognitionResult = JSON.parse(event.data);
        setLastResult(data);
        setFrameCount((c) => c + 1);

        if (data.newly_marked?.length > 0) {
          data.newly_marked.forEach((face) => {
            setMarkedStudents((prev) => new Map(prev).set(face.student_id, face));
          });
        }
      } catch {
        // Ignore parse errors
      }
    };

    ws.onerror = () => toast.error('WebSocket error. Check server connection.');
    ws.onclose = () => {
      if (isActive) toast.error('Recognition stream disconnected.');
    };

    wsRef.current = ws;
  }, [WS_URL, isActive]);

  const startRecognition = () => {
    if (!sessionId.trim()) {
      toast.error('Please enter a session ID first.');
      return;
    }
    connectWebSocket(sessionId);
    setIsActive(true);

    // Capture and send frames every 500ms
    intervalRef.current = setInterval(() => {
      const imageSrc = webcamRef.current?.getScreenshot();
      if (imageSrc && wsRef.current?.readyState === WebSocket.OPEN) {
        const base64 = imageSrc.split(',')[1];
        wsRef.current.send(JSON.stringify({ frame: base64 }));
      }
    }, 500);

    // FPS counter
    fpsTimerRef.current = setInterval(() => {
      setFps(frameCount);
      setFrameCount(0);
    }, 1000);
  };

  const stopRecognition = () => {
    setIsActive(false);
    if (intervalRef.current) clearInterval(intervalRef.current);
    if (fpsTimerRef.current) clearInterval(fpsTimerRef.current);
    wsRef.current?.close();
    wsRef.current = null;
    toast.success(`Session complete. ${markedStudents.size} students marked present.`);
  };

  useEffect(() => {
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
      if (fpsTimerRef.current) clearInterval(fpsTimerRef.current);
      wsRef.current?.close();
    };
  }, []);

  return (
    <DashboardLayout title="Face Recognition Attendance">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Camera + Controls */}
        <div className="lg:col-span-2 space-y-4">
          {/* Session Setup */}
          <div className="rounded-xl bg-white p-5 shadow-card">
            <h3 className="mb-3 text-sm font-semibold text-gray-700">Session Configuration</h3>
            <div className="flex gap-3">
              <input
                type="text"
                value={sessionId}
                onChange={(e) => setSessionId(e.target.value)}
                placeholder="Enter Attendance Session ID"
                className="flex-1 rounded-lg border border-gray-200 px-4 py-2.5 text-sm focus:border-primary-400 focus:outline-none"
                disabled={isActive}
              />
              {!isActive ? (
                <button
                  onClick={startRecognition}
                  className="flex items-center gap-2 rounded-lg bg-primary-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-primary-700"
                >
                  <Camera size={16} />
                  Start
                </button>
              ) : (
                <button
                  onClick={stopRecognition}
                  className="flex items-center gap-2 rounded-lg bg-red-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-red-700"
                >
                  <StopCircle size={16} />
                  Stop
                </button>
              )}
            </div>
          </div>

          {/* Webcam Feed */}
          <div className="relative rounded-xl bg-black overflow-hidden shadow-card">
            <Webcam
              ref={webcamRef}
              screenshotFormat="image/jpeg"
              screenshotQuality={0.8}
              videoConstraints={{ width: 1280, height: 720, facingMode: 'user' }}
              className="w-full"
              mirrored
            />

            {/* Overlay: status indicators */}
            {isActive && (
              <div className="absolute top-3 left-3 flex items-center gap-2">
                <div className="flex items-center gap-1.5 rounded-full bg-red-600/90 px-3 py-1 text-xs text-white backdrop-blur-sm">
                  <span className="h-2 w-2 rounded-full bg-white animate-pulse" />
                  LIVE
                </div>
                <div className="rounded-full bg-black/50 px-3 py-1 text-xs text-white backdrop-blur-sm">
                  <Zap size={12} className="mr-1 inline" />
                  {fps} FPS
                </div>
              </div>
            )}

            {/* Real-time stats overlay */}
            {lastResult && isActive && (
              <div className="absolute bottom-3 left-3 right-3 flex justify-between">
                <div className="rounded-lg bg-black/60 px-3 py-2 text-xs text-white backdrop-blur-sm">
                  👤 Detected: {lastResult.total_faces} faces
                </div>
                <div className="rounded-lg bg-green-600/80 px-3 py-2 text-xs text-white backdrop-blur-sm">
                  ✅ Recognized: {lastResult.recognized.length}
                </div>
                {lastResult.unknown > 0 && (
                  <div className="rounded-lg bg-amber-600/80 px-3 py-2 text-xs text-white backdrop-blur-sm">
                    ❓ Unknown: {lastResult.unknown}
                  </div>
                )}
              </div>
            )}

            {!isActive && (
              <div className="absolute inset-0 flex items-center justify-center bg-black/40">
                <div className="text-center text-white">
                  <Camera size={48} className="mx-auto mb-2 opacity-60" />
                  <p className="text-sm opacity-60">Enter session ID and click Start to begin</p>
                </div>
              </div>
            )}
          </div>

          {/* Processing stats */}
          {lastResult && (
            <div className="grid grid-cols-4 gap-3">
              {[
                { label: 'Faces', value: lastResult.total_faces, color: 'text-primary-600' },
                { label: 'Recognized', value: lastResult.recognized.length, color: 'text-green-600' },
                { label: 'Unknown', value: lastResult.unknown, color: 'text-amber-600' },
                { label: 'Process (ms)', value: lastResult.processing_ms, color: 'text-gray-600' },
              ].map(({ label, value, color }) => (
                <div key={label} className="rounded-lg bg-white p-3 text-center shadow-card">
                  <p className={`text-xl font-bold ${color}`}>{value}</p>
                  <p className="text-xs text-gray-500">{label}</p>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Marked Students List */}
        <div className="space-y-4">
          <div className="rounded-xl bg-white p-5 shadow-card">
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-sm font-semibold text-gray-700">Marked Present</h3>
              <div className="flex items-center gap-1.5 rounded-full bg-green-100 px-3 py-1">
                <Users size={12} className="text-green-600" />
                <span className="text-xs font-medium text-green-700">{markedStudents.size}</span>
              </div>
            </div>

            {markedStudents.size === 0 ? (
              <div className="py-8 text-center">
                <Camera size={32} className="mx-auto mb-2 text-gray-300" />
                <p className="text-xs text-gray-400">
                  Students will appear here as they are recognized
                </p>
              </div>
            ) : (
              <ul className="space-y-2">
                {Array.from(markedStudents.values()).map((face) => (
                  <li
                    key={face.student_id}
                    className="flex items-center gap-3 rounded-lg bg-green-50 px-3 py-2.5"
                  >
                    <CheckCircle size={16} className="shrink-0 text-green-600" />
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-xs font-medium text-gray-800">
                        {face.name ?? `Student ${face.student_id.slice(0, 8)}...`}
                      </p>
                      <p className="text-xs text-gray-400">
                        Confidence: {(face.confidence * 100).toFixed(1)}%
                      </p>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>

          {/* Instructions */}
          <div className="rounded-xl border border-amber-200 bg-amber-50 p-4">
            <div className="flex items-center gap-2 mb-2">
              <AlertCircle size={16} className="text-amber-600" />
              <p className="text-xs font-semibold text-amber-800">Tips for accuracy</p>
            </div>
            <ul className="space-y-1 text-xs text-amber-700">
              <li>• Ensure good lighting in the room</li>
              <li>• Students should face the camera</li>
              <li>• Keep 1-3 meter distance</li>
              <li>• Avoid strong backlighting</li>
              <li>• Register face in 5+ images for better accuracy</li>
            </ul>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
