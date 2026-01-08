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
        <div className="fixed inset-0 z-[10000] flex items-center justify-center p-4 bg-black/40 backdrop-blur-sm transition-opacity">
            <div className="bg-white rounded-2xl shadow-premium w-full max-w-md overflow-hidden transition-soft">
                <div className="bg-brand-emerald p-6 text-white text-center">
                    <h2 className="text-2xl font-bold font-display">FeldDetails</h2>
                    <p className="opacity-90">Schlag anlegen</p>
                </div>

                <div className="p-8 space-y-6">
                    <div className="flex items-center justify-between p-4 bg-brand-honeydew rounded-xl border border-brand-emerald/20">
                        <span className="text-brand-forest font-medium">Berechnete Fläche:</span>
                        <span className="text-2xl font-bold text-brand-forest">{fieldData?.size.toFixed(2)} <span className="text-sm font-normal">ha</span></span>
                    </div>

                    <div className="space-y-2">
                        <label className="text-sm font-semibold text-gray-700 ml-1">Feldbezeichnung</label>
                        <input
                            type="text"
                            className="w-full p-4 border border-gray-200 rounded-xl focus:ring-2 focus:ring-brand-emerald focus:border-brand-emerald outline-none transition-soft bg-gray-50/50"
                            placeholder="z.B. Hausacker Süd"
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            autoFocus
                        />
                    </div>

                    <div className="flex gap-3 pt-2">
                        <button
                            onClick={onClose}
                            className="flex-1 px-6 py-4 rounded-xl border border-gray-200 text-gray-600 font-bold hover:bg-gray-50 transition-soft"
                        >
                            Abbrechen
                        </button>
                        <button
                            onClick={() => onSubmit(name)}
                            className="flex-1 px-6 py-4 rounded-xl bg-brand-emerald text-white font-bold shadow-soft hover:bg-brand-forest transition-soft"
                        >
                            Speichern
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}
