'use client';

import { useState } from "react";
import Link from "next/link";
import TerraSidebar, { SidebarItem } from "@/components/layout/TerraSidebar";
import MapWrapper from "@/components/gis/MapWrapper";
import FieldDetailPane from "@/components/farms/FieldDetailPane";
import { calculateArea } from "@/lib/gis";
import { Field, Operation, CropYear } from "@/lib/types";
import OptimizerView from "@/components/planning/OptimizerView";
import AddMeasureForm from "@/components/measures/AddMeasureForm";

interface FarmDetailsClientProps {
    farm: {
        id: string;
        name: string;
    };
    fields: Field[];
    featureCollection: any;
}

export default function FarmDetailsClient({ farm, fields, featureCollection }: FarmDetailsClientProps) {
    const [selectedFieldId, setSelectedFieldId] = useState<string | null>(null);
    const [activeCategory, setActiveCategory] = useState<'fields' | 'measures' | 'planning'>('fields');
    const [showAddForm, setShowAddForm] = useState(false);

    // Extract all measures from all fields for the "Measures" tab
    const allMeasures = fields.flatMap(f =>
        (f.cropYears || []).flatMap(cy =>
            cy.ops.map(op => ({ ...op, fieldName: f.name, fieldId: f.id }))
        )
    ).sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime());

    const selectedField = fields.find(f => f.id === selectedFieldId);

    return (
        <div className="flex h-screen w-full bg-[#1a2e2a] overflow-hidden">
            {/* Left Sidebar */}
            <TerraSidebar
                title={activeCategory === 'fields' ? "Ihre Felder" : activeCategory === 'planning' ? "Optimierung" : "Alle Maßnahmen"}
                activeCategory={activeCategory}
                onCategoryChange={setActiveCategory}
                footer={
                    activeCategory === 'fields' ? (
                        <Link
                            href={`/farms/${farm.id}/add-field`}
                            className="flex items-center justify-center gap-2 w-full py-4 bg-brand-emerald/10 hover:bg-brand-emerald/20 text-brand-emerald rounded-2xl transition-all group border border-brand-emerald/20"
                        >
                            <div className="w-6 h-6 rounded-full bg-brand-emerald text-white flex items-center justify-center group-hover:scale-110 transition-transform">
                                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M12 4v16m8-8H4" /></svg>
                            </div>
                            <span className="font-bold">Feld hinzufügen</span>
                        </Link>
                    ) : activeCategory === 'planning' ? (
                        <div className="p-4 bg-brand-emerald/5 border border-brand-emerald/10 rounded-2xl">
                            <p className="text-[10px] font-bold text-brand-emerald/60 uppercase tracking-widest text-center">KI-Optimierung Aktiv</p>
                        </div>
                    ) : (
                        <button
                            onClick={() => setShowAddForm(true)}
                            className="flex items-center justify-center gap-2 w-full py-4 bg-brand-emerald/10 hover:bg-brand-emerald/20 text-brand-emerald rounded-2xl transition-all group border border-brand-emerald/20"
                        >
                            <div className="w-6 h-6 rounded-full bg-brand-emerald text-white flex items-center justify-center group-hover:scale-110 transition-transform">
                                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M12 4v16m8-8H4" /></svg>
                            </div>
                            <span className="font-bold">Maßnahme erfassen</span>
                        </button>
                    )
                }
            >
                {activeCategory === 'fields' ? (
                    fields.length === 0 ? (
                        <div className="py-20 text-center px-4">
                            <div className="w-16 h-16 bg-white/5 rounded-3xl flex items-center justify-center mx-auto mb-4 border border-white/5">
                                <svg className="w-8 h-8 text-white/20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                            </div>
                            <p className="text-white/40 font-medium italic">Keine Felder angelegt</p>
                        </div>
                    ) : (
                        fields.map(field => {
                            return (
                                <SidebarItem
                                    key={field.id}
                                    name={field.name || "Unbenannt"}
                                    subtitle={`${field.size.toFixed(2)} ha`}
                                    active={selectedFieldId === field.id}
                                    onClick={() => setSelectedFieldId(field.id)}
                                    shape={
                                        <div className={`w-12 h-12 rounded-2xl flex items-center justify-center transition-all duration-300 shadow-sm ${selectedFieldId === field.id
                                            ? 'bg-white/20 shadow-inner scale-110'
                                            : 'bg-brand-emerald/10 border border-brand-emerald/20'
                                            }`}>
                                            <svg className={`w-7 h-7 ${selectedFieldId === field.id ? 'text-white' : 'text-brand-emerald'}`} viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                                <path d="M21 19l-7-14L4 19" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
                                                <path d="M12 19h9M3 19h4" strokeWidth="2.5" strokeLinecap="round" />
                                                <path d="M9 13l2-2 3 3" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" strokeOpacity="0.5" />
                                            </svg>
                                        </div>
                                    }
                                />
                            );
                        })
                    )
                ) : activeCategory === 'planning' ? (
                    <OptimizerView fields={fields} />
                ) : (
                    allMeasures.length === 0 ? (
                        <div className="py-20 text-center px-4">
                            <div className="w-16 h-16 bg-white/5 rounded-3xl flex items-center justify-center mx-auto mb-4 border border-white/5">
                                <svg className="w-8 h-8 text-white/20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                            </div>
                            <p className="text-white/40 font-medium italic">Keine Maßnahmen erfasst</p>
                        </div>
                    ) : (
                        allMeasures.map(op => (
                            <SidebarItem
                                key={op.id}
                                name={op.product || op.type}
                                subtitle={`${new Date(op.date).toLocaleDateString('de-AT')} • ${op.fieldName}`}
                                onClick={() => setSelectedFieldId(op.fieldId || null)}
                                shape={
                                    <div className="w-12 h-12 rounded-2xl bg-brand-emerald/10 border border-brand-emerald/20 flex items-center justify-center">
                                        <svg className="w-6 h-6 text-brand-emerald" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                                        </svg>
                                    </div>
                                }
                            />
                        ))
                    )
                )}
            </TerraSidebar>

            {/* Main Map Content */}
            <main className="flex-1 relative h-full">
                <MapWrapper
                    featureCollection={featureCollection}
                    selectedFieldId={selectedFieldId}
                    onSelectField={(f) => setSelectedFieldId(f.id)}
                />

                {/* Sliding Detail Pane */}
                {selectedField && (
                    <FieldDetailPane
                        field={selectedField}
                        onClose={() => setSelectedFieldId(null)}
                    />
                )}

                {/* General Add Measure Selector */}
                {showAddForm && !selectedField && (
                    <div className="fixed inset-0 z-[3000] flex items-center justify-center p-4 bg-brand-forest/70 backdrop-blur-md">
                        <div className="bg-brand-forest rounded-[2.5rem] p-8 max-w-md w-full shadow-2xl border border-white/20 animate-in zoom-in-95 duration-300">
                            <h3 className="text-2xl font-black mb-1 text-white tracking-tight">Feld auswählen</h3>
                            <p className="text-brand-emerald font-bold text-[10px] uppercase tracking-[0.2em] mb-8">Wohin kommt die Maßnahme?</p>
                            <div className="space-y-3 max-h-60 overflow-y-auto pr-2 custom-scrollbar">
                                {fields.map(f => (
                                    <button
                                        key={f.id}
                                        onClick={() => {
                                            setSelectedFieldId(f.id);
                                            setShowAddForm(false);
                                        }}
                                        className="w-full p-5 text-left font-black text-white bg-white/10 hover:bg-brand-emerald/20 rounded-2xl transition-all border border-white/10 hover:border-brand-emerald/40 flex items-center justify-between group"
                                    >
                                        <span className="truncate">{f.name}</span>
                                        <div className="w-8 h-8 rounded-full bg-white/10 flex items-center justify-center group-hover:bg-brand-emerald text-white/70 group-hover:text-white transition-all shadow-sm">
                                            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M9 5l7 7-7 7" /></svg>
                                        </div>
                                    </button>
                                ))}
                            </div>
                            <button
                                onClick={() => setShowAddForm(false)}
                                className="w-full mt-8 py-4 border border-white/10 rounded-2xl font-black uppercase text-xs tracking-widest text-white/50 hover:bg-white/10 hover:text-white transition-all"
                            >
                                Abbrechen
                            </button>
                        </div>
                    </div>
                )}
            </main>
        </div>
    );
}
