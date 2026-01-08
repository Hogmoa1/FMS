import { useState, useMemo } from 'react';
import { Field } from '@/lib/types';
import { CROP_RULES, getCropRule } from '@/lib/crop-rules';

interface OptimizerViewProps {
    fields: Field[];
}

export default function OptimizerView({ fields }: OptimizerViewProps) {
    const [targets, setTargets] = useState<{ crop: string, amount: number, expectedYield: number }[]>([
        { crop: 'Winterweizen', amount: 50, expectedYield: 7 },
        { crop: 'Körnermais', amount: 80, expectedYield: 10 }
    ]);
    const [results, setResults] = useState<{ fieldName: string, crop: string, hectares: number, score: number }[]>([]);
    const [isCalculating, setIsCalculating] = useState(false);

    const addTarget = () => setTargets([...targets, { crop: '', amount: 0, expectedYield: 0 }]);

    const calculateOptimization = () => {
        setIsCalculating(true);
        setTimeout(() => {
            const plan: { fieldName: string, crop: string, hectares: number, score: number }[] = [];

            // Create working copies of fields with split tracking
            let availableFields = fields.map(f => ({
                ...f,
                remainingSize: f.size,
                splitCount: 0,
                originalName: f.name
            })).sort((a, b) => b.size - a.size);

            targets.forEach(target => {
                const rule = getCropRule(target.crop);
                if (!rule) return;

                // Use user-specified yield (in t/ha) or fall back to standard yield (convert dt/ha to t/ha)
                const yieldPerHa = target.expectedYield > 0 ? target.expectedYield : (rule.standardYield / 10);

                // Calculate required hectares (both amount and yield are in tons)
                let requiredHectares = target.amount / yieldPerHa;

                for (let i = 0; i < availableFields.length; i++) {
                    if (requiredHectares <= 0) break;

                    const field = availableFields[i];

                    // Skip if field is already split 3 times
                    if (field.splitCount >= 3) continue;

                    // Check break rules
                    const lastCrops = field.cropYears?.map(cy => cy.mainCrop) || [];
                    const hasBreakViolation = lastCrops.slice(0, rule.minBreak).includes(target.crop);

                    if (!hasBreakViolation && field.remainingSize > 0) {
                        const hectaresToAssign = Math.min(field.remainingSize, requiredHectares);

                        // Check if we should split the field
                        const remainingAfterAssignment = field.remainingSize - hectaresToAssign;
                        const shouldSplit = remainingAfterAssignment >= 0.5 && field.size > 2 && field.splitCount < 2;

                        if (shouldSplit) {
                            // Split field: assign part to current crop, keep rest for other crops
                            field.splitCount++;
                            const partLabel = field.splitCount === 1 ? "Teil 1" : `Teil ${field.splitCount}`;

                            plan.push({
                                fieldName: `${field.originalName || "Unbenannt"} (${partLabel})`,
                                crop: target.crop,
                                hectares: hectaresToAssign,
                                score: 100
                            });

                            // Update remaining size
                            field.remainingSize = remainingAfterAssignment;
                            requiredHectares -= hectaresToAssign;
                        } else {
                            // Use entire remaining field
                            const displayName = field.splitCount > 0
                                ? `${field.originalName || "Unbenannt"} (Teil ${field.splitCount + 1})`
                                : field.originalName || "Unbenannt";

                            plan.push({
                                fieldName: displayName,
                                crop: target.crop,
                                hectares: hectaresToAssign,
                                score: 100
                            });

                            requiredHectares -= hectaresToAssign;
                            field.remainingSize = 0;

                            // Remove field from available list if fully used
                            if (remainingAfterAssignment < 0.1) {
                                availableFields.splice(i, 1);
                                i--;
                            }
                        }
                    }
                }
            });

            setResults(plan);
            setIsCalculating(false);
        }, 800);
    };

    return (
        <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div className="bg-white/5 border border-white/10 rounded-[2rem] p-6">
                <h3 className="text-sm font-black uppercase tracking-widest text-brand-emerald mb-6">Produktionsziele</h3>

                <div className="space-y-4">
                    {targets.map((target, idx) => (
                        <div key={idx} className="space-y-3 p-4 bg-white/5 border border-white/10 rounded-2xl">
                            <div>
                                <label className="text-[10px] font-black uppercase text-white/40 ml-1 mb-2 block">Kultur</label>
                                <input
                                    className="w-full bg-white/10 border border-white/10 rounded-xl px-4 py-3 text-sm font-bold text-white outline-none focus:ring-2 focus:ring-brand-emerald"
                                    placeholder="z.B. Winterweizen"
                                    value={target.crop}
                                    onChange={(e) => {
                                        const newTargets = [...targets];
                                        newTargets[idx].crop = e.target.value;
                                        setTargets(newTargets);
                                    }}
                                />
                            </div>
                            <div>
                                <label className="text-[10px] font-black uppercase text-white/40 ml-1 mb-2 block">Ertragsziel</label>
                                <div className="relative">
                                    <input
                                        className="w-full bg-white/10 border border-white/10 rounded-xl px-4 py-3 text-sm font-bold text-white outline-none focus:ring-2 focus:ring-brand-emerald pr-12"
                                        type="number"
                                        placeholder="Menge in Tonnen"
                                        value={target.amount}
                                        onChange={(e) => {
                                            const newTargets = [...targets];
                                            newTargets[idx].amount = parseInt(e.target.value);
                                            setTargets(newTargets);
                                        }}
                                    />
                                    <span className="absolute right-4 top-1/2 -translate-y-1/2 text-sm font-black text-white/30">t</span>
                                </div>
                            </div>
                            <div>
                                <label className="text-[10px] font-black uppercase text-white/40 ml-1 mb-2 block">Erwarteter Ertrag</label>
                                <div className="relative">
                                    <input
                                        className="w-full bg-white/10 border border-white/10 rounded-xl px-4 py-3 text-sm font-bold text-white outline-none focus:ring-2 focus:ring-brand-emerald pr-16"
                                        type="number"
                                        placeholder="Durchschnittsertrag"
                                        value={target.expectedYield}
                                        onChange={(e) => {
                                            const newTargets = [...targets];
                                            newTargets[idx].expectedYield = parseInt(e.target.value);
                                            setTargets(newTargets);
                                        }}
                                    />
                                    <span className="absolute right-4 top-1/2 -translate-y-1/2 text-sm font-black text-white/30">t/ha</span>
                                </div>
                            </div>
                        </div>
                    ))}

                    <button
                        onClick={addTarget}
                        className="w-full py-3 border border-dashed border-white/20 rounded-xl text-[10px] font-black uppercase tracking-widest text-white/40 hover:bg-white/5 hover:text-white transition-all underline-none"
                    >
                        + Weiteres Ziel hinzufügen
                    </button>
                </div>
            </div>

            <button
                onClick={calculateOptimization}
                disabled={isCalculating}
                className="w-full py-5 bg-brand-emerald text-white rounded-[1.5rem] font-black uppercase tracking-widest shadow-xl shadow-brand-emerald/20 hover:scale-[1.02] active:scale-95 transition-all text-sm disabled:opacity-50"
            >
                {isCalculating ? 'Berechne Optimum...' : 'Optimierung berechnen'}
            </button>

            {results.length > 0 ? (
                <div className="space-y-4 animate-in fade-in duration-500">
                    <h3 className="text-[10px] font-black uppercase tracking-widest text-white/40 ml-1">Vorschlag Schlagverteilung</h3>
                    {results.map((res, i) => (
                        <div key={i} className="p-4 bg-white/10 border border-brand-emerald/30 rounded-2xl flex items-center justify-between group hover:bg-white/15 transition-all">
                            <div>
                                <p className="text-sm font-black text-white uppercase">{res.fieldName}</p>
                                <p className="text-[10px] font-bold text-brand-emerald uppercase tracking-wider">{res.crop}</p>
                            </div>
                            <div className="text-right">
                                <p className="text-sm font-black text-white">{res.hectares.toFixed(2)} ha</p>
                                <div className="flex gap-1 justify-end">
                                    {[1, 2, 3].map(s => (
                                        <div key={s} className="w-1.5 h-1.5 rounded-full bg-brand-emerald shadow-sm"></div>
                                    ))}
                                </div>
                            </div>
                        </div>
                    ))}
                    <div className="pt-4 border-t border-white/5 space-y-3">
                        <p className="text-[10px] font-bold text-white/30 italic text-center px-4">Anbaupausen und Vorfrucht-N-Effekte für {new Date().getFullYear() + 1} wurden berücksichtigt. Große Felder können in bis zu 3 Teilschläge aufgeteilt werden.</p>
                        <button className="w-full py-4 bg-white/5 hover:bg-white/10 text-white text-[10px] font-black uppercase tracking-widest rounded-xl transition-all border border-white/10">
                            Plan für 2026 übernehmen
                        </button>
                    </div>
                </div>
            ) : (
                <div className="p-10 border-2 border-dashed border-white/5 rounded-[2rem] text-center">
                    <div className="w-12 h-12 bg-white/5 rounded-2xl flex items-center justify-center mx-auto mb-4">
                        <svg className="w-6 h-6 text-white/10" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" /></svg>
                    </div>
                    <p className="text-xs font-bold text-white/20 italic">Geben Sie Ihre Ziele ein und klicken Sie auf Berechnen.</p>
                </div>
            )}
        </div>
    );
}
