import { useState } from "react";
import { Upload, FileText, Info, Activity, Scale, Percent, Flame, Lightbulb } from "lucide-react";
import { motion } from "motion/react";

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.07, delayChildren: 0.05 } },
};
const item = {
  hidden: { opacity: 0, y: 14 },
  show: { opacity: 1, y: 0, transition: { duration: 0.35, ease: [0.22, 1, 0.36, 1] } },
};

interface InBodyData {
  date: string;
  weight: number;
  bodyFat: number;
  muscleMass: number;
  bmr: number;
  fileName: string;
}

export function InBodyUpload() {
  const [uploadedData, setUploadedData] = useState<InBodyData | null>(() => {
    const stored = localStorage.getItem('nutritrack_inbody');
    return stored ? JSON.parse(stored) : null;
  });

  const [dragActive, setDragActive] = useState(false);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0]);
    }
  };

  const handleFile = (file: File) => {
    // Simulate file processing
    // In a real app with Supabase, you would:
    // 1. Upload the file to Supabase Storage
    // 2. Use OCR or manual input to extract InBody data
    // 3. Store structured data in Supabase database

    // Mock data extraction
    const mockData: InBodyData = {
      date: new Date().toISOString(),
      weight: 70.5,
      bodyFat: 18.5,
      muscleMass: 34.2,
      bmr: 1650,
      fileName: file.name,
    };

    localStorage.setItem('nutritrack_inbody', JSON.stringify(mockData));
    setUploadedData(mockData);
  };

  const compositionStats = uploadedData ? [
    { label: "Weight", value: `${uploadedData.weight} kg`, icon: Scale, accent: "text-primary", chip: "bg-secondary" },
    { label: "Body Fat", value: `${uploadedData.bodyFat}%`, icon: Percent, accent: "text-strength", chip: "bg-strength-soft" },
    { label: "Muscle Mass", value: `${uploadedData.muscleMass} kg`, icon: Activity, accent: "text-nutrition", chip: "bg-nutrition-soft" },
    { label: "Basal Metabolic Rate", value: `${uploadedData.bmr} kcal`, icon: Flame, accent: "text-[#5b8def]", chip: "bg-secondary" },
  ] : [];

  return (
    <div className="p-8">
      <motion.div initial="hidden" animate="show" variants={container} className="max-w-4xl mx-auto space-y-6">
        <motion.div variants={item} className="flex items-center gap-3">
          <span className="w-11 h-11 rounded-2xl bg-strength-soft text-strength flex items-center justify-center">
            <Activity className="w-5 h-5" />
          </span>
          <div>
            <h1 className="text-2xl font-display font-semibold text-foreground">InBody Test Results</h1>
            <p className="text-muted-foreground mt-0.5">Upload your InBody test results for personalized analysis</p>
          </div>
        </motion.div>

        {/* Upload Area */}
        <motion.div
          variants={item}
          onDragEnter={handleDrag}
          onDragLeave={handleDrag}
          onDragOver={handleDrag}
          onDrop={handleDrop}
          className={`surface-card p-12 border-2 border-dashed transition-all duration-200 ${
            dragActive
              ? 'border-strength bg-strength-soft/40 scale-[1.01]'
              : 'border-border/70'
          }`}
        >
          <div className="text-center">
            <span className={`w-16 h-16 rounded-2xl flex items-center justify-center mx-auto mb-4 transition-colors ${dragActive ? 'bg-strength text-strength-foreground' : 'bg-secondary text-muted-foreground'}`}>
              <Upload className="w-7 h-7" />
            </span>
            <h3 className="font-display font-medium text-foreground mb-2">Upload InBody Results</h3>
            <p className="text-sm text-muted-foreground mb-4">
              Drag and drop your InBody test PDF or image, or click to browse
            </p>
            <input
              type="file"
              id="file-upload"
              accept="image/*,.pdf"
              onChange={handleChange}
              className="hidden"
            />
            <label
              htmlFor="file-upload"
              className="inline-block px-6 py-2.5 bg-strength text-strength-foreground rounded-xl hover:brightness-110 active:scale-[0.98] transition-all duration-150 cursor-pointer shadow-[0_10px_24px_-10px_rgba(230,81,0,0.5)]"
            >
              Choose File
            </label>
            <p className="text-xs text-muted-foreground mt-3">
              Supports PDF, JPG, PNG (max 10MB)
            </p>
          </div>
        </motion.div>

        {/* Info Box */}
        <motion.div variants={item} className="bg-secondary/60 p-4 rounded-2xl border border-border/60 flex gap-3">
          <span className="w-9 h-9 rounded-xl bg-secondary text-primary flex items-center justify-center shrink-0">
            <Info className="w-4 h-4" />
          </span>
          <div className="text-sm text-foreground/75">
            <p className="font-medium text-foreground mb-1">Note: File upload simulation</p>
            <p>
              With Supabase connected, files would be securely uploaded to cloud storage and analyzed.
              The system would extract body composition data and adjust your meal plans accordingly.
            </p>
          </div>
        </motion.div>

        {/* Uploaded Data Display */}
        {uploadedData && (
          <motion.div variants={item} className="space-y-4">
            <div className="surface-card p-6">
              <div className="flex items-center gap-3.5">
                <span className="w-11 h-11 rounded-xl bg-strength-soft text-strength flex items-center justify-center shrink-0">
                  <FileText className="w-5 h-5" />
                </span>
                <div className="flex-1">
                  <h3 className="font-medium text-foreground">{uploadedData.fileName}</h3>
                  <p className="text-sm text-muted-foreground">
                    Uploaded on {new Date(uploadedData.date).toLocaleDateString()}
                  </p>
                </div>
              </div>
            </div>

            <div className="surface-card p-6">
              <h2 className="font-display font-medium text-foreground mb-4">Body Composition Analysis</h2>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                {compositionStats.map(({ label, value, icon: Icon, accent, chip }) => (
                  <div key={label} className="p-4 rounded-xl bg-secondary/50">
                    <span className={`w-9 h-9 rounded-xl ${chip} ${accent} flex items-center justify-center mb-3`}>
                      <Icon className="w-4 h-4" />
                    </span>
                    <div className="text-sm text-muted-foreground mb-1">{label}</div>
                    <div className={`text-xl font-display font-semibold ${accent}`}>{value}</div>
                  </div>
                ))}
              </div>
            </div>

            <div className="surface-card p-6 bg-gradient-to-br from-nutrition-soft/50 to-transparent border-nutrition/15">
              <div className="flex items-center gap-2.5 mb-3">
                <span className="w-9 h-9 rounded-xl bg-nutrition-soft text-nutrition flex items-center justify-center">
                  <Lightbulb className="w-4 h-4" />
                </span>
                <h3 className="font-display font-medium text-foreground">Personalized Recommendations</h3>
              </div>
              <ul className="space-y-2.5 text-sm text-foreground/75">
                <li className="flex items-start gap-2.5">
                  <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-nutrition shrink-0" />
                  Your BMR suggests a daily caloric intake of <span className="font-medium text-foreground mx-1">{uploadedData.bmr + 300}</span> calories for maintenance
                </li>
                <li className="flex items-start gap-2.5">
                  <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-nutrition shrink-0" />
                  Body fat percentage indicates you're in a healthy range
                </li>
                <li className="flex items-start gap-2.5">
                  <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-nutrition shrink-0" />
                  Muscle mass is good — maintain protein intake at <span className="font-medium text-foreground mx-1">{Math.round(uploadedData.muscleMass * 2)}g</span> per day
                </li>
                <li className="flex items-start gap-2.5">
                  <span className="mt-1.5 w-1.5 h-1.5 rounded-full bg-nutrition shrink-0" />
                  Consider adding strength training 3–4 times per week
                </li>
              </ul>
            </div>
          </motion.div>
        )}
      </motion.div>
    </div>
  );
}
