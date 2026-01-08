'use client';

import { useState } from 'react';
import { createMeasure } from '@/app/actions/measures';

interface AddMeasureFormProps {
    fieldId: string;
    fieldName: string;
    onClose: () => void;
}

export default function AddMeasureForm({ fieldId, fieldName, onClose }: AddMeasureFormProps) {
    const [type, setType] = useState('FERTILIZATION');
    const [isSubmitting, setIsSubmitting] = useState(false);

    const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
        e.preventDefault();
        setIsSubmitting(true);
        const formData = new FormData(e.currentTarget);
        try {
            await createMeasure(formData);
            onClose();
        } catch (error) {
            console.error("Failed to create measure:", error);
            alert("Fehler beim Speichern der Maßnahme.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <div className="fixed inset-0 bg-brand-forest/70 backdrop-blur-md flex items-center justify-center z-[2000] p-4 animate-in fade-in duration-300">
            <div className="bg-brand-forest w-full max-w-xl rounded-[2.5rem] shadow-2xl overflow-hidden border border-white/20 animate-in zoom-in-95 duration-300">
                <div className="p-8 border-b border-white/20 flex justify-between items-center bg-white/5">
                    <div>
                        <h2 className="text-2xl font-black tracking-tight text-white">Maßnahme erfassen</h2>
                        <p className="text-brand-emerald font-bold text-[10px] uppercase tracking-widest mt-1">{fieldName}</p>
                    </div>
                    <button
                        onClick={onClose}
                        className="w-10 h-10 rounded-full bg-white/10 hover:bg-white/20 flex items-center justify-center transition-colors text-white"
                    >
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M6 18L18 6M6 6l12 12" /></svg>
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="p-8 space-y-6">
                    <input type="hidden" name="fieldId" value={fieldId} />

                    <div className="grid grid-cols-2 gap-6">
                        <div className="space-y-2">
                            <label className="text-[10px] font-black uppercase tracking-wider text-white/80 ml-1">Datum</label>
                            <input
                                required
                                type="date"
                                name="date"
                                defaultValue={new Date().toISOString().split('T')[0]}
                                className="w-full p-4 bg-white/5 border border-white/30 rounded-2xl focus:ring-2 focus:ring-brand-emerald focus:border-brand-emerald outline-none transition-all font-bold text-white color-scheme-dark"
                            />
                        </div>
                        <div className="space-y-2">
                            <label className="text-[10px] font-black uppercase tracking-wider text-white/80 ml-1">Typ</label>
                            <select
                                name="type"
                                value={type}
                                onChange={(e) => setType(e.target.value)}
                                className="w-full p-4 bg-white/5 border border-white/30 rounded-2xl focus:ring-2 focus:ring-brand-emerald focus:border-brand-emerald outline-none transition-all font-bold text-white appearance-none cursor-pointer"
                            >
                                <option value="FERTILIZATION" className="bg-brand-forest">Düngung</option>
                                <option value="PROTECTION" className="bg-brand-forest">Pflanzenschutz</option>
                                <option value="SOWING" className="bg-brand-forest">Aussaat</option>
                                <option value="HARVEST" className="bg-brand-forest">Ernte</option>
                                <option value="TILLAGE" className="bg-brand-forest">Bodenbearbeitung</option>
                                <option value="MULCHING" className="bg-brand-forest">Mulchen</option>
                            </select>
                        </div>
                    </div>

                    <div className="space-y-2">
                        <label className="text-[10px] font-black uppercase tracking-wider text-white/80 ml-1">Produkt / Sorte / Mittel</label>
                        <input
                            required
                            type="text"
                            name="product"
                            placeholder="z.B. Gülle, Harnstoff, Elatus Era..."
                            className="w-full p-4 bg-white/5 border border-white/30 rounded-2xl focus:ring-2 focus:ring-brand-emerald focus:border-brand-emerald outline-none transition-all font-bold text-white placeholder:text-white/40"
                        />
                    </div>

                    <div className="grid grid-cols-2 gap-6">
                        <div className="space-y-2">
                            <label className="text-[10px] font-black uppercase tracking-wider text-white/80 ml-1">Menge pro Hektar</label>
                            <input
                                type="number"
                                step="0.01"
                                name="amount"
                                className="w-full p-4 bg-white/5 border border-white/30 rounded-2xl focus:ring-2 focus:ring-brand-emerald focus:border-brand-emerald outline-none transition-all font-bold text-white"
                            />
                        </div>
                        <div className="space-y-2">
                            <label className="text-[10px] font-black uppercase tracking-wider text-white/80 ml-1">Einheit</label>
                            <input
                                type="text"
                                name="unit"
                                placeholder="kg/ha, m3/ha, l/ha"
                                className="w-full p-4 bg-white/5 border border-white/30 rounded-2xl focus:ring-2 focus:ring-brand-emerald focus:border-brand-emerald outline-none transition-all font-bold text-white placeholder:text-white/40"
                            />
                        </div>
                    </div>

                    {type === 'FERTILIZATION' && (
                        <div className="p-6 bg-brand-emerald/10 border border-brand-emerald/30 rounded-3xl space-y-4">
                            <h3 className="text-[10px] font-black uppercase tracking-widest text-brand-emerald">Nährstoffgehalt (kg/ha)</h3>
                            <div className="grid grid-cols-3 gap-4">
                                <div className="space-y-2 text-center">
                                    <label className="text-[8px] font-black uppercase text-white/70">N (gesamt)</label>
                                    <input type="number" name="n_total" className="w-full p-3 bg-brand-forest border border-white/30 rounded-xl focus:ring-2 focus:ring-brand-emerald outline-none font-bold text-center text-white" />
                                </div>
                                <div className="space-y-2 text-center">
                                    <label className="text-[8px] font-black uppercase text-white/70">P2O5</label>
                                    <input type="number" name="p2o5" className="w-full p-3 bg-brand-forest border border-white/30 rounded-xl focus:ring-2 focus:ring-brand-emerald outline-none font-bold text-center text-white" />
                                </div>
                                <div className="space-y-2 text-center">
                                    <label className="text-[8px] font-black uppercase text-white/70">K2O</label>
                                    <input type="number" name="k2o" className="w-full p-3 bg-brand-forest border border-white/30 rounded-xl focus:ring-2 focus:ring-brand-emerald outline-none font-bold text-center text-white" />
                                </div>
                            </div>
                        </div>
                    )}

                    <div className="space-y-2">
                        <label className="text-[10px] font-black uppercase tracking-wider text-white/80 ml-1">Bemerkungen / Grund</label>
                        <textarea
                            name="description"
                            rows={2}
                            className="w-full p-4 bg-white/5 border border-white/30 rounded-2xl focus:ring-2 focus:ring-brand-emerald focus:border-brand-emerald outline-none transition-all font-bold resize-none text-white placeholder:text-white/40"
                        ></textarea>
                    </div>

                    <button
                        disabled={isSubmitting}
                        type="submit"
                        className="w-full py-5 bg-brand-emerald text-white rounded-[1.5rem] font-black uppercase tracking-widest shadow-xl shadow-brand-emerald/20 hover:scale-[1.02] active:scale-95 transition-all disabled:opacity-50"
                    >
                        {isSubmitting ? 'Wird gespeichert...' : 'Maßnahme Speichern'}
                    </button>
                </form>
            </div>

            <style jsx>{`
                .color-scheme-dark {
                    color-scheme: dark;
                }
            `}</style>
        </div>
    );
}
