import { useState, useRef, useEffect } from 'react';
import { Camera, Scan, RotateCw, Volume2, HelpCircle, Award, Check, AlertCircle } from 'lucide-react';
import DashboardLayout from '@/components/layout/DashboardLayout';
import toast from 'react-hot-toast';

interface Model3D {
  id: string;
  name: string;
  category: string;
  description: string;
  quiz: {
    question: string;
    options: string[];
    answer: number;
  }[];
}

const MODELS: Model3D[] = [
  {
    id: 'heart',
    name: 'Human Heart Anatomy',
    category: 'Biology / Medical Sciences',
    description: 'The human heart is a muscular organ that pumps blood through the blood vessels of the circulatory system. It consists of four chambers: two upper atria and two lower ventricles.',
    quiz: [
      { question: 'Which chamber pumps oxygenated blood to the body?', options: ['Left Ventricle', 'Right Atrium', 'Left Atrium', 'Right Ventricle'], answer: 0 },
      { question: 'What prevents backflow of blood in the heart?', options: ['Ventricles', 'Valves', 'Atria', 'Arteries'], answer: 1 }
    ]
  },
  {
    id: 'solar',
    name: 'Solar System Heliocentric Orbit',
    category: 'Astronomy / Physics',
    description: 'The Solar System is the gravitationally bound system of the Sun and the objects that orbit it. It formed 4.6 billion years ago from the gravitational collapse of a giant interstellar molecular cloud.',
    quiz: [
      { question: 'Which planet is closest to the Sun?', options: ['Venus', 'Mars', 'Mercury', 'Earth'], answer: 2 },
      { question: 'Which planet has the most prominent ring system?', options: ['Saturn', 'Jupiter', 'Neptune', 'Uranus'], answer: 0 }
    ]
  },
  {
    id: 'circuit',
    name: 'Parallel AC Circuit Flow',
    category: 'Electrical Engineering',
    description: 'In a parallel circuit, the voltage across each of the components is the same, and the total current is the sum of the currents through each component.',
    quiz: [
      { question: 'What remains constant across all branches in a parallel circuit?', options: ['Current', 'Voltage', 'Resistance', 'Power'], answer: 1 }
    ]
  }
];

export default function StudentAREducationPage() {
  const [activeTab, setActiveTab] = useState<'scan' | 'view'>('scan');
  const [selectedModel, setSelectedModel] = useState<Model3D>(MODELS[0]);
  const [scanning, setScanning] = useState(false);
  const [scanProgress, setScanProgress] = useState(0);
  const [cameraActive, setCameraActive] = useState(false);
  const [yaw, setYaw] = useState(0);
  const [pitch, setPitch] = useState(0);
  const [zoom, setZoom] = useState(1);
  const [quizScore, setQuizScore] = useState<number | null>(null);
  const [userAnswers, setUserAnswers] = useState<Record<number, number>>({});
  
  const videoRef = useRef<HTMLVideoElement>(null);

  // Toggle Camera
  const startCamera = async () => {
    try {
      setCameraActive(true);
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        videoRef.current.play();
      }
    } catch (err) {
      toast.error('Webcam access denied. Simulating textbook scanner.');
    }
  };

  const stopCamera = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      const stream = videoRef.current.srcObject as MediaStream;
      stream.getTracks().forEach((track) => track.stop());
    }
    setCameraActive(false);
  };

  // Simulated Scanning
  const handleScan = () => {
    if (!cameraActive) {
      toast.error('Please activate camera scanner first!');
      return;
    }
    setScanning(true);
    setScanProgress(0);
    const interval = setInterval(() => {
      setScanProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval);
          setScanning(false);
          setActiveTab('view');
          toast.success(`Marker detected: "${selectedModel.name}" loaded!`);
          stopCamera();
          return 100;
        }
        return prev + 10;
      });
    }, 300);
  };

  // Text-To-Speech
  const speakExplanation = () => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(selectedModel.description);
      utterance.rate = 0.95;
      window.speechSynthesis.speak(utterance);
      toast.success('Playing audio description...');
    } else {
      toast.error('Text-to-speech is not supported in this browser.');
    }
  };

  // 3D Visualizer Dragging Simulator
  const handleMouseMove = (e: React.MouseEvent) => {
    if (e.buttons === 1) {
      setYaw((prev) => prev + e.movementX * 0.5);
      setPitch((prev) => Math.max(-45, Math.min(45, prev + e.movementY * 0.5)));
    }
  };

  // Reset Quiz
  useEffect(() => {
    setQuizScore(null);
    setUserAnswers({});
  }, [selectedModel]);

  const checkQuiz = () => {
    let score = 0;
    selectedModel.quiz.forEach((q, idx) => {
      if (userAnswers[idx] === q.answer) score++;
    });
    setQuizScore(score);
  };

  return (
    <DashboardLayout title="AR Augmented Reality Classrooms">
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Left Side: Viewer/Scanner */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex border-b border-gray-100 pb-3 justify-between items-center flex-wrap gap-2">
            <div className="flex gap-2">
              <button
                onClick={() => {
                  setActiveTab('scan');
                  startCamera();
                }}
                className={`rounded-lg px-4 py-2 text-xs font-bold transition-all ${
                  activeTab === 'scan' ? 'bg-primary-600 text-white shadow-md' : 'bg-gray-100 text-gray-500 hover:bg-gray-200'
                }`}
              >
                1. Marker Scanner
              </button>
              <button
                onClick={() => {
                  setActiveTab('view');
                  stopCamera();
                }}
                className={`rounded-lg px-4 py-2 text-xs font-bold transition-all ${
                  activeTab === 'view' ? 'bg-primary-600 text-white shadow-md' : 'bg-gray-100 text-gray-500 hover:bg-gray-200'
                }`}
              >
                2. 3D Model Explorer
              </button>
            </div>

            <select
              value={selectedModel.id}
              onChange={(e) => {
                const found = MODELS.find((m) => m.id === e.target.value);
                if (found) setSelectedModel(found);
              }}
              className="rounded-lg border border-gray-200 py-1.5 px-3 text-xs text-gray-600 font-bold focus:outline-none bg-white"
            >
              {MODELS.map((m) => <option key={m.id} value={m.id}>{m.name}</option>)}
            </select>
          </div>

          {activeTab === 'scan' ? (
            /* SCANNER INTERFACE */
            <div className="relative rounded-2xl bg-black aspect-video overflow-hidden flex items-center justify-center border-4 border-gray-800 shadow-lg">
              {cameraActive ? (
                <video ref={videoRef} className="absolute inset-0 w-full h-full object-cover" muted playsInline />
              ) : (
                <div className="text-center text-gray-500 space-y-2 p-6">
                  <Camera size={48} className="mx-auto text-gray-600 animate-pulse" />
                  <p className="text-xs">Camera is offline. Click button below to activate webcam.</p>
                </div>
              )}

              {/* Holographic HUD Overlay */}
              {cameraActive && (
                <div className="absolute inset-0 pointer-events-none border border-green-500/20 p-6 flex flex-col justify-between">
                  <div className="flex justify-between text-green-500 font-mono text-[10px]">
                    <span>SYS_HUD: OK</span>
                    <span>MARKER: LOOKING FOR TEXTBOOK MARKER</span>
                  </div>
                  {/* Center Crosshair */}
                  <div className="mx-auto my-auto w-36 h-36 border-2 border-dashed border-green-500/40 rounded-full flex items-center justify-center">
                    <Scan size={36} className="text-green-500/60 animate-pulse" />
                  </div>
                  {scanning && (
                    <div className="w-full bg-black/70 border border-green-500/30 p-3 rounded-lg max-w-sm mx-auto space-y-2">
                      <div className="flex justify-between text-[10px] text-green-500 font-mono">
                        <span>SCANNING TEXTBOOK MARKER...</span>
                        <span>{scanProgress}%</span>
                      </div>
                      <div className="w-full h-1 bg-gray-800 rounded-full overflow-hidden">
                        <div className="h-full bg-green-500 transition-all duration-300" style={{ width: `${scanProgress}%` }} />
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Active controls bar */}
              <div className="absolute bottom-4 left-1/2 -translate-x-1/2 flex gap-3 z-10">
                {!cameraActive ? (
                  <button
                    onClick={startCamera}
                    className="flex items-center gap-1.5 rounded-full bg-primary-600 px-5 py-2.5 text-xs font-bold text-white hover:bg-primary-700 shadow-lg"
                  >
                    Activate Camera
                  </button>
                ) : (
                  <>
                    <button
                      onClick={handleScan}
                      disabled={scanning}
                      className="flex items-center gap-1.5 rounded-full bg-green-600 px-5 py-2.5 text-xs font-bold text-white hover:bg-green-700 shadow-lg disabled:opacity-50"
                    >
                      <Scan size={14} />
                      Scan Textbook Page
                    </button>
                    <button
                      onClick={stopCamera}
                      className="flex items-center gap-1.5 rounded-full bg-red-600 px-4 py-2.5 text-xs font-bold text-white hover:bg-red-700 shadow-lg"
                    >
                      Stop Camera
                    </button>
                  </>
                )}
              </div>
            </div>
          ) : (
            /* 3D RENDER EXPLORER */
            <div
              onMouseMove={handleMouseMove}
              className="relative rounded-2xl bg-gradient-to-b from-gray-900 to-black aspect-video overflow-hidden border-4 border-gray-800 shadow-lg flex items-center justify-center cursor-grab active:cursor-grabbing select-none"
            >
              {/* Virtual 3D Canvas rendering vectors using inline SVG and CSS 3D transforms */}
              <svg className="w-48 h-48 drop-shadow-[0_0_20px_rgba(99,102,241,0.5)]" viewBox="0 0 100 100" style={{
                transform: `rotateX(${pitch}deg) rotateY(${yaw}deg) scale(${zoom})`,
                transition: 'transform 0.1s ease-out'
              }}>
                {selectedModel.id === 'heart' && (
                  <>
                    {/* A beautiful glowing heart vector assembly */}
                    <path d="M50 85 C20 60 5 40 5 25 A15 15 0 0 1 35 10 C42 18 50 25 50 25 C50 25 58 18 65 10 A15 15 0 0 1 95 25 C95 40 80 60 50 85 Z" fill="#ef4444" />
                    {/* Inner aorta structures */}
                    <path d="M50 25 C45 20 40 10 40 0 C45 0 50 10 50 25 Z" fill="#3b82f6" />
                    <path d="M55 25 C60 18 65 5 65 0 C60 0 55 10 55 25 Z" fill="#ef4444" />
                  </>
                )}
                {selectedModel.id === 'solar' && (
                  <>
                    {/* Sun */}
                    <circle cx="50" cy="50" r="14" fill="#f59e0b" className="animate-pulse" />
                    {/* Orbit lines */}
                    <circle cx="50" cy="50" r="26" fill="none" stroke="rgba(255,255,255,0.1)" strokeWidth="0.5" />
                    <circle cx="50" cy="50" r="38" fill="none" stroke="rgba(255,255,255,0.1)" strokeWidth="0.5" />
                    {/* Planet 1 */}
                    <circle cx="68" cy="32" r="3.5" fill="#3b82f6" />
                    {/* Planet 2 */}
                    <circle cx="23" cy="77" r="5" fill="#f97316" />
                  </>
                )}
                {selectedModel.id === 'circuit' && (
                  <>
                    {/* Resistor / capacitor circuits */}
                    <rect x="15" y="45" width="20" height="10" rx="2" fill="none" stroke="#6366f1" strokeWidth="2" />
                    <line x1="5" y1="50" x2="15" y2="50" stroke="#6366f1" strokeWidth="2" />
                    <line x1="35" y1="50" x2="65" y2="50" stroke="#6366f1" strokeWidth="2" />
                    <circle cx="50" cy="50" r="4" fill="#10b981" />
                    {/* Parallel branch */}
                    <path d="M50 20 L50 80" stroke="#6366f1" strokeWidth="2" />
                    <rect x="65" y="25" width="20" height="10" rx="2" fill="none" stroke="#10b981" strokeWidth="2" />
                    <rect x="65" y="65" width="20" height="10" rx="2" fill="none" stroke="#ef4444" strokeWidth="2" />
                  </>
                )}
              </svg>

              {/* Instructions layer overlay */}
              <div className="absolute top-4 left-4 text-white/80 font-mono text-[10px] space-y-1 bg-black/60 p-3 rounded-lg backdrop-blur-sm pointer-events-none">
                <p>MODEL: {selectedModel.name.toUpperCase()}</p>
                <p>ROTATION: Yaw {yaw.toFixed(0)}° | Pitch {pitch.toFixed(0)}°</p>
                <p>ZOOM: {zoom.toFixed(1)}x</p>
                <p className="text-gray-400 mt-1 flex items-center gap-1">
                  <RotateCw size={10} className="animate-spin" />
                  Drag mouse to rotate model
                </p>
              </div>

              {/* Controls bar */}
              <div className="absolute right-4 bottom-4 flex flex-col gap-2">
                <button
                  onClick={() => setZoom((z) => Math.min(2, z + 0.1))}
                  className="w-8 h-8 rounded-full bg-white/20 hover:bg-white/35 text-white font-bold flex items-center justify-center text-sm shadow-md"
                >
                  +
                </button>
                <button
                  onClick={() => setZoom((z) => Math.max(0.5, z - 0.1))}
                  className="w-8 h-8 rounded-full bg-white/20 hover:bg-white/35 text-white font-bold flex items-center justify-center text-sm shadow-md"
                >
                  -
                </button>
                <button
                  onClick={speakExplanation}
                  className="w-8 h-8 rounded-full bg-primary-600 hover:bg-primary-700 text-white flex items-center justify-center shadow-lg"
                  title="Audio Explanation"
                >
                  <Volume2 size={16} />
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Right Side: Informative & Quiz panels */}
        <div className="space-y-6">
          {/* Explanation Card */}
          <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100 space-y-3">
            <span className="text-[10px] text-primary-500 font-bold uppercase">{selectedModel.category}</span>
            <h3 className="text-base font-bold text-gray-800">{selectedModel.name}</h3>
            <p className="text-xs text-gray-500 leading-relaxed">{selectedModel.description}</p>
          </div>

          {/* Quick Quiz Card */}
          <div className="rounded-xl bg-white p-6 shadow-card border border-gray-100 space-y-4">
            <h3 className="text-sm font-bold text-gray-800 flex items-center gap-2 border-b border-gray-50 pb-3">
              <HelpCircle size={18} className="text-amber-500" />
              Interactive Quiz Module
            </h3>

            <div className="space-y-4">
              {selectedModel.quiz.map((q, qIdx) => (
                <div key={qIdx} className="space-y-2 text-xs">
                  <p className="font-semibold text-gray-700">{qIdx + 1}. {q.question}</p>
                  <div className="grid grid-cols-1 gap-1.5">
                    {q.options.map((opt, optIdx) => (
                      <button
                        key={optIdx}
                        onClick={() => setUserAnswers((prev) => ({ ...prev, [qIdx]: optIdx }))}
                        className={`w-full text-left p-2 rounded-lg border text-xs font-medium transition-all ${
                          userAnswers[qIdx] === optIdx
                            ? 'border-primary-500 bg-primary-50/10 text-primary-700 font-bold'
                            : 'border-gray-200 text-gray-500 hover:bg-gray-50'
                        }`}
                      >
                        {opt}
                      </button>
                    ))}
                  </div>
                </div>
              ))}

              {quizScore === null ? (
                <button
                  onClick={checkQuiz}
                  className="flex w-full items-center justify-center gap-1.5 rounded-lg bg-primary-600 py-2.5 text-xs font-bold text-white hover:bg-primary-700 shadow-md shadow-primary-600/20"
                >
                  <Award size={14} />
                  Submit Answers
                </button>
              ) : (
                <div className="rounded-lg bg-emerald-50 p-4 border border-emerald-100 flex items-center justify-between text-xs">
                  <div className="space-y-1">
                    <p className="text-emerald-800 font-bold flex items-center gap-1">
                      <Check size={14} />
                      Quiz Evaluation
                    </p>
                    <p className="text-emerald-600 font-semibold">Your Score: {quizScore} / {selectedModel.quiz.length}</p>
                  </div>
                  <button
                    onClick={() => {
                      setQuizScore(null);
                      setUserAnswers({});
                    }}
                    className="text-[10px] text-emerald-800 font-bold hover:underline"
                  >
                    Retake
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
