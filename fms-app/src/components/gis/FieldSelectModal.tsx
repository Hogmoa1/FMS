'use client';

import { useState, useEffect } from "react";

interface FieldSelectModalProps {
    isOpen: boolean;
    onClose: () => void;
    onSubmit: (name: string) => void;
    fieldData: {
        size: number;
        originalName?: string;
    } | null;
}

export default function FieldSelectModal({ isOpen, onClose, onSubmit, fieldData }: FieldSelectModalProps) {
    const [name, setName] = useState("");

    useEffect(() => {
        if (fieldData?.originalName) {
            setName(fieldData.originalName);
        } else {
            setName("");
        }
    }, [fieldData]);

    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 z-[10000] flex items-center justify-center p-4 bg-brand-forest/70 backdrop-blur-md transition-opacity">
            <div className="bg-brand-forest rounded-[2.5rem] shadow-2xl w-full max-w-md overflow-hidden border border-white/20 animate-in zoom-in-95 duration-300">
                <div className="bg-white/5 border-b border-white/20 p-8 text-center">
                    <h2 className="text-2xl font-black font-display text-white tracking-tight">Feld Details</h2>
                    <p className="text-brand-emerald font-bold text-[10px] uppercase tracking-widest mt-1">Schlag anlegen</p>
                </div>

                <div className="p-8 space-y-6">
                    <div className="flex items-center justify-between p-5 bg-white/10 rounded-2xl border border-white/20">
                        <span className="text-white/70 font-bold text-sm">Berechnete Fläche:</span>
                        <span className="text-2xl font-black text-white">{fieldData?.size.toFixed(2)} <span className="text-xs font-bold text-white/50 uppercase">ha</span></span>
                    </div>

                    <div className="space-y-2">
                        <label className="text-[10px] font-black uppercase tracking-wider text-white/70 ml-1">Feldbezeichnung</label>
                        <input
                            type="text"
                            className="w-full p-4 border border-white/30 rounded-2xl focus:ring-2 focus:ring-brand-emerald focus:border-brand-emerald outline-none transition-all bg-white/5 text-white font-bold placeholder:text-white/30"
                            placeholder="z.B. Hausacker Süd"
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            autoFocus
                        />
                    </div>

                    <div className="flex gap-4 pt-2">
                        <button
                            onClick={onClose}
                            className="flex-1 px-6 py-4 rounded-xl border border-white/20 text-white/60 font-black uppercase text-xs tracking-widest hover:bg-white/10 hover:text-white transition-all"
                        >
                            Abbrechen
                        </button>
                        <button
                            onClick={() => onSubmit(name)}
                            className="flex-1 px-6 py-4 rounded-xl bg-brand-emerald text-white font-black uppercase text-xs tracking-widest shadow-lg shadow-brand-emerald/20 hover:scale-[1.02] active:scale-95 transition-all"
                        >
                            Speichern
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}
