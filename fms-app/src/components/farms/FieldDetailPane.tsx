'use client';

import { useState, useMemo } from 'react';
import { Field, Operation, CropYear } from "@/lib/types";
import AddMeasureForm from "@/components/measures/AddMeasureForm";
import { updateCropYear } from '@/app/actions/measures';

interface FieldDetailPaneProps {
    field: Field;
    onClose: () => void;
}

export default function FieldDetailPane({ field, onClose }: FieldDetailPaneProps) {
    const [showAddForm, setShowAddForm] = useState(false);
    const [isEditingCrop, setIsEditingCrop] = useState(false);
    const [isSavingCrop, setIsSavingCrop] = useState(false);
    const currentYear = new Date().getFullYear();

    const currentCropYear = useMemo(() =>
        field.cropYears?.find(cy => cy.year === currentYear) || field.cropYears?.[0],
        [field, currentYear]);

    const previousCropYear = useMemo(() =>
        field.cropYears?.find(cy => cy.year === (currentCropYear?.year || currentYear) - 1),
        [field, currentCropYear, currentYear]);

    const balance = useMemo(() => {
        if (!currentCropYear) return { n: 0, p: 0, k: 0, pre_n: 0 };

        const n_ops = currentCropYear.ops.reduce((sum, op) => sum + (op.n_total || 0), 0);
        const pre_n = previousCropYear?.n_saldo_effect || 0;

        return {
            n: n_ops + pre_n,
            p: currentCropYear.ops.reduce((sum, op) => sum + (op.p2o5 || 0), 0),
            k: currentCropYear.ops.reduce((sum, op) => sum + (op.k2o || 0), 0),
            pre_n
        };
    }, [currentCropYear, previousCropYear]);

    const handleUpdateCrop = async (e: React.FormEvent<HTMLFormElement>) => {
        e.preventDefault();
        setIsSavingCrop(true);
        const formData = new FormData(e.currentTarget);
        try {
            await updateCropYear(formData);
            setIsEditingCrop(false);
        } catch (error) {
            console.error("Failed to update crop:", error);
            alert("Fehler beim Speichern der Kultur.");
        } finally {
            setIsSavingCrop(false);
        }
    };

    return (
        <div className="absolute top-4 right-4 bottom-4 w-[450px] bg-brand-forest rounded-[2.5rem] shadow-2xl flex flex-col overflow-hidden z-[1000] border border-white/20 animate-in slide-in-from-right duration-500">
            {/* Header */}
            <div className="p-8 border-b border-white/20 relative bg-white/5">
                <button
                    onClick={onClose}
                    className="absolute top-8 right-8 w-10 h-10 rounded-full bg-white/10 hover:bg-white/20 flex items-center justify-center transition-colors text-white"
                >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M6 18L18 6M6 6l12 12" /></svg>
                </button>
                <div className="mb-2 flex items-center gap-3">
                    <span className="px-3 py-1 bg-brand-emerald text-[10px] font-black uppercase tracking-widest rounded-full text-white">FELDSTÜCK</span>
                    <span className="text-white/70 font-bold text-xs">{field.size.toFixed(2)} ha</span>
                </div>
                <h2 className="text-3xl font-black tracking-tight text-white">{field.name || "Unbenanntes Feld"}</h2>
            </div>

            <div className="flex-1 overflow-y-auto p-8 custom-scrollbar space-y-10">
                {/* Current Crop Section */}
                <section>
                    <h3 className="text-[10px] font-black uppercase tracking-[0.2em] text-white/60 mb-4">Aktuelle Kultur (Jahr {currentCropYear?.year || currentYear})</h3>

                    {isEditingCrop ? (
                        <form onSubmit={handleUpdateCrop} className="p-6 bg-white/10 border border-brand-emerald/40 rounded-3xl space-y-4 animate-in slide-in-from-top duration-300">
                            <input type="hidden" name="id" value={currentCropYear?.id} />
                            <div className="space-y-2">
                                <label className="text-[10px] font-black uppercase text-white/50 ml-1">Hauptfrucht</label>
                                <input
                                    name="mainCrop"
                                    defaultValue={currentCropYear?.mainCrop === 'Unbekannt' ? '' : currentCropYear?.mainCrop}
                                    placeholder="z.B. Winterweizen"
                                    required
                                    className="w-full p-4 bg-brand-forest border border-white/20 rounded-2xl text-white font-bold focus:ring-2 focus:ring-brand-emerald outline-none"
                                />
                            </div>
                            <div className="space-y-2">
                                <label className="text-[10px] font-black uppercase text-white/50 ml-1">Sorte</label>
                                <input
                                    name="variety"
                                    defaultValue={currentCropYear?.variety || ''}
                                    placeholder="z.B. Bernstein"
                                    className="w-full p-4 bg-brand-forest border border-white/20 rounded-2xl text-white font-bold focus:ring-2 focus:ring-brand-emerald outline-none"
                                />
                            </div>
                            <div className="flex gap-3 pt-2">
                                <button
                                    type="button"
                                    onClick={() => setIsEditingCrop(false)}
                                    className="flex-1 py-3 text-xs font-black uppercase tracking-widest text-white/40 hover:text-white transition-colors"
                                >
                                    Abbrechen
                                </button>
                                <button
                                    disabled={isSavingCrop}
                                    type="submit"
                                    className="flex-1 py-3 bg-brand-emerald text-white rounded-xl text-xs font-black uppercase tracking-widest shadow-lg shadow-brand-emerald/20 hover:scale-[1.02] active:scale-95 transition-all"
                                >
                                    {isSavingCrop ? '...' : 'Speichern'}
                                </button>
                            </div>
                        </form>
                    ) : (
                        <div
                            onClick={() => setIsEditingCrop(true)}
                            className="p-6 bg-white/10 border border-white/20 rounded-3xl flex items-center gap-5 hover:bg-white/20 hover:border-brand-emerald/40 transition-all cursor-pointer group"
                        >
                            <div className="w-14 h-14 bg-brand-emerald/30 rounded-2xl flex items-center justify-center shadow-inner group-hover:scale-105 transition-transform">
                                <svg className="w-8 h-8 text-brand-emerald" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5s3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                                </svg>
                            </div>
                            <div className="flex-1">
                                <p className="font-black text-white text-xl leading-tight">{currentCropYear?.mainCrop && currentCropYear.mainCrop !== 'Unbekannt' ? currentCropYear.mainCrop : "Frucht wählen"}</p>
                                <p className="text-xs font-semibold text-brand-emerald">{currentCropYear?.variety || "Keine Sorte eingetragen"}</p>
                            </div>
                            <svg className="w-5 h-5 text-white/20 group-hover:text-brand-emerald transition-colors" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M15.232 5.232l3.536 3.536m-2.036-5.036a2.5 2.5 0 113.536 3.536L6.5 21.036H3v-3.572L16.732 3.732z" /></svg>
                        </div>
                    )}
                </section>

                {/* Nutrient Balance (Düngerkonto) */}
                <section>
                    <h3 className="text-[10px] font-black uppercase tracking-[0.2em] text-white/60 mb-4">Düngerkonto (kg/ha)</h3>
                    <div className="grid grid-cols-3 gap-3 text-center">
                        <div className="p-4 bg-white/10 rounded-2xl border border-white/20 flex flex-col items-center">
                            <span className="text-[10px] font-bold text-white/60 uppercase mb-1">N (Stickst.)</span>
                            <span className={`text-2xl font-black ${balance.n > 170 ? 'text-red-400' : 'text-white'}`}>{balance.n.toFixed(0)}</span>
                            {balance.pre_n !== 0 && (
                                <span className="text-[8px] font-bold text-brand-emerald mt-1">inkl. {balance.pre_n} Vorkultur</span>
                            )}
                        </div>
                        <div className="p-4 bg-white/10 rounded-2xl border border-white/20 flex flex-col items-center">
                            <span className="text-[10px] font-bold text-white/60 uppercase mb-1">P2O5</span>
                            <span className="text-2xl font-black text-white">{balance.p.toFixed(0)}</span>
                        </div>
                        <div className="p-4 bg-white/10 rounded-2xl border border-white/20 flex flex-col items-center">
                            <span className="text-[10px] font-bold text-white/60 uppercase mb-1">K2O</span>
                            <span className="text-2xl font-black text-white">{balance.k.toFixed(0)}</span>
                        </div>
                    </div>
                </section>

                {/* Operations History */}
                <section>
                    <div className="flex items-center justify-between mb-4">
                        <h3 className="text-[10px] font-black uppercase tracking-[0.2em] text-white/60">Maßnahmenverlauf</h3>
                        <button className="text-[10px] font-black text-brand-emerald hover:text-white transition-colors">ALLE ANZEIGEN</button>
                    </div>

                    <div className="space-y-3">
                        {!currentCropYear?.ops.length && (
                            <p className="py-8 text-center text-xs font-medium italic text-white/40 border-2 border-dashed border-white/20 rounded-3xl">Noch keine Maßnahmen erfasst</p>
                        )}
                        {currentCropYear?.ops.slice(0, 5).map(op => (
                            <div key={op.id} className="p-4 bg-white/10 border border-white/20 rounded-2xl flex items-center gap-4 hover:border-brand-emerald/40 transition-all group cursor-pointer hover:bg-white/20">
                                <div className="w-10 h-10 rounded-xl bg-white/10 flex items-center justify-center group-hover:bg-brand-emerald/20 transition-colors shadow-sm">
                                    <svg className="w-5 h-5 text-white/50 group-hover:text-brand-emerald transition-colors" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                                    </svg>
                                </div>
                                <div className="flex-1 min-w-0">
                                    <p className="text-sm font-black text-white uppercase tracking-tight truncate">{op.product || op.type}</p>
                                    <p className="text-[10px] font-bold text-white/50">{new Date(op.date).toLocaleDateString('de-AT')}</p>
                                </div>
                                {op.amount && (
                                    <div className="text-right">
                                        <p className="text-xs font-black text-white">{op.amount} <span className="text-[8px] text-white/50 font-bold uppercase">{op.unit || 'kg/ha'}</span></p>
                                    </div>
                                )}
                            </div>
                        ))}
                    </div>
                </section>
            </div>

            {/* Footer Action */}
            <div className="p-8 border-t border-white/20 bg-white/5 backdrop-blur-sm">
                <button
                    onClick={() => setShowAddForm(true)}
                    className="w-full py-5 bg-brand-emerald text-white rounded-3xl font-black uppercase tracking-widest shadow-xl shadow-brand-emerald/20 hover:scale-[1.02] active:scale-95 transition-all text-sm"
                >
                    Maßnahme erfassen
                </button>
            </div>

            {showAddForm && (
                <AddMeasureForm
                    fieldId={field.id}
                    fieldName={field.name || "Unbenanntes Feld"}
                    onClose={() => setShowAddForm(false)}
                />
            )}
        </div>
    );
}
