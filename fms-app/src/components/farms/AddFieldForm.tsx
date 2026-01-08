'use client';

import { useState, useTransition, useEffect, useRef } from 'react';
import { createField } from '@/app/actions/farms';
import { bulkCreateFields } from '@/app/actions/import';
import { geocodeAddress } from '@/app/actions/gis';
import MapWrapper from '@/components/gis/MapWrapper';
import shp from 'shpjs';
import { useRouter } from 'next/navigation';

interface AddFieldFormProps {
    farmId: string;
    farmAddress?: string;
}

interface ImportedField {
    id: string;
    name: string;
    size: number;
    geometry: any;
}

import { detectArea } from '@/lib/gis';

export default function AddFieldForm({ farmId, farmAddress }: AddFieldFormProps) {
    const router = useRouter();
    const [isPending, startTransition] = useTransition();
    const [selection, setSelection] = useState<{ geometry: string, size: number, name: string } | null>(null);
    const [center, setCenter] = useState<{ lat: number; lng: number } | null>(null);
    const [fieldName, setFieldName] = useState("Feld 20");
    const [importedFields, setImportedFields] = useState<ImportedField[]>([]);
    const [isReviewing, setIsReviewing] = useState(false);
    const fileInputRef = useRef<HTMLInputElement>(null);

    useEffect(() => {
        if (farmAddress) {
            geocodeAddress(farmAddress).then(setCenter).catch(console.error);
        }
    }, [farmAddress]);

    const handleFieldSelect = (data: { geometry: string, size: number, name?: string }) => {
        setSelection({
            geometry: data.geometry,
            size: data.size,
            name: data.name || fieldName
        });
    };

    const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (!file) return;

        try {
            const buffer = await file.arrayBuffer();
            const geojson: any = await shp(buffer);

            // Normalize shpjs output (it can be an array or a single object)
            const collection = Array.isArray(geojson) ? geojson[0] : geojson;

            if (collection.type === 'FeatureCollection') {
                const fields = collection.features.map((f: any, index: number) => {
                    const props = f.properties || {};
                    const size = detectArea(props, f.geometry);

                    return {
                        id: Math.random().toString(36).substr(2, 9),
                        name: props.name || props.SCHLAG_NAME || props.NAME || `Importiertes Feld ${index + 1}`,
                        size: size,
                        geometry: f.geometry
                    };
                });
                setImportedFields(fields);
                setIsReviewing(true);
            }
        } catch (err) {
            console.error("Shapefile Error:", err);
            alert("Fehler beim Verarbeiten des Shapefiles. Bitte lade eine .zip Datei mit .shp, .dbf, .shx hoch.");
        }
    };

    const handleSaveSingle = async () => {
        if (!selection) return;

        const formData = new FormData();
        formData.append('farmId', farmId);
        formData.append('name', fieldName);
        formData.append('size', selection.size.toString());
        formData.append('geometry', selection.geometry);

        startTransition(async () => {
            try {
                await createField(formData);
                router.push(`/farms/${farmId}`);
            } catch (err) {
                console.error(err);
                alert("Fehler beim Speichern");
            }
        });
    };

    const handleBulkSave = async () => {
        if (!importedFields.length) return;

        startTransition(async () => {
            const result = await bulkCreateFields(
                farmId,
                importedFields.map(f => ({
                    name: f.name,
                    size: f.size,
                    geometry: JSON.stringify(f.geometry)
                }))
            );

            if (result.success) {
                router.push(`/farms/${farmId}`);
            } else {
                alert("Fehler beim Importieren: " + result.error);
            }
        });
    };

    const updateImportedName = (id: string, newName: string) => {
        setImportedFields(prev => prev.map(f => f.id === id ? { ...f, name: newName } : f));
    };

    return (
        <div className="flex h-screen w-full bg-[#2d2d2d] overflow-hidden">
            {/* Redesigned Sidebar Form */}
            <aside className="w-[380px] bg-[#2d2d2d] flex flex-col h-full border-r border-white/5 relative shadow-2xl z-50">
                {/* Back Button & Logo Header */}
                <div className="p-8 pb-4 flex items-center justify-between">
                    <div className="flex items-center gap-4">
                        <button onClick={() => isReviewing ? setIsReviewing(false) : window.history.back()} className="text-white/60 hover:text-white transition-colors">
                            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M15 19l-7-7 7-7" /></svg>
                        </button>
                        <div className="flex items-center gap-2">
                            <div className="w-8 h-8 bg-brand-emerald rounded-lg flex items-center justify-center">
                                <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" /></svg>
                            </div>
                            <span className="text-xl font-black tracking-tighter text-white">FMS</span>
                        </div>
                    </div>
                </div>

                <div className="flex-1 overflow-y-auto custom-scrollbar">
                    {!isReviewing ? (
                        <div className="px-8 py-6">
                            <div className="flex items-center justify-between mb-8">
                                <h2 className="text-sm font-black uppercase tracking-[0.2em] text-gray-400">Neues Feld</h2>
                                <div className="flex gap-2">
                                    <button className="w-9 h-9 flex items-center justify-center rounded-lg bg-white/5 text-gray-400 hover:text-white border border-white/5">
                                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M3 10h10a8 8 0 018 8v2M3 10l6 6m-6-6l6-6" /></svg>
                                    </button>
                                    <button className="w-9 h-9 flex items-center justify-center rounded-lg bg-white/5 text-gray-400 hover:text-white border border-white/5">
                                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M21 10H11a8 8 0 00-8 8v2m18-10l-6 6m6-6l-6-6" /></svg>
                                    </button>
                                </div>
                            </div>

                            {/* Selection Toggle Button */}
                            <button className="w-full py-3 px-4 bg-white/10 hover:bg-white/15 border border-white/10 rounded-xl flex items-center gap-3 transition-colors mb-4 group">
                                <div className="w-8 h-8 flex items-center justify-center text-gray-400 group-hover:text-white">
                                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 8V4m0 0h4M4 4l5 5m11-1V4m0 0h-4m4 0l-5 5M4 16v4m0 0h4m-4 0l5-5m11 5l-5-5m5 5v-4m0 4h-4" /></svg>
                                </div>
                                <span className="text-sm font-bold text-gray-200">Feld auf Karte wählen</span>
                            </button>

                            {/* Shapefile Upload Button */}
                            <input type="file" ref={fileInputRef} className="hidden" accept=".zip,.shp" onChange={handleFileUpload} />
                            <button
                                onClick={() => fileInputRef.current?.click()}
                                className="w-full py-3 px-4 bg-white/5 hover:bg-white/10 border border-white/5 rounded-xl flex items-center gap-3 transition-colors mb-8 group"
                            >
                                <div className="w-8 h-8 flex items-center justify-center text-gray-500 group-hover:text-[#10b981]">
                                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" /></svg>
                                </div>
                                <span className="text-sm font-bold text-gray-400">Shapefile hochladen</span>
                            </button>

                            {/* Form Fields */}
                            <div className="space-y-6">
                                <div className="relative group">
                                    <label className="absolute -top-3 left-3 bg-[#2d2d2d] px-2 text-[10px] font-black uppercase tracking-widest text-gray-500 group-focus-within:text-[#10b981] transition-colors">
                                        Feldname
                                    </label>
                                    <input
                                        type="text"
                                        value={fieldName}
                                        onChange={(e) => setFieldName(e.target.value)}
                                        className="w-full bg-transparent border-2 border-white/10 rounded-xl px-4 py-3.5 text-white font-bold outline-none focus:border-[#10b981] transition-colors"
                                    />
                                </div>

                                <button
                                    onClick={handleSaveSingle}
                                    disabled={!selection || isPending}
                                    className="w-full bg-[#10b981] hover:bg-[#10b981]/90 disabled:opacity-30 disabled:grayscale text-white font-black uppercase tracking-widest py-3.5 rounded-xl shadow-xl transition-all"
                                >
                                    {isPending ? 'Erstellt...' : 'Erstellen'}
                                </button>
                            </div>
                        </div>
                    ) : (
                        <div className="px-8 py-6">
                            <h2 className="text-sm font-black uppercase tracking-[0.2em] text-[#10b981] mb-6">Import-Review</h2>
                            <p className="text-xs text-white/40 mb-8 italic">Wir haben {importedFields.length} Felder gefunden. Bitte benenne sie und starte den Import.</p>

                            <div className="space-y-4">
                                {importedFields.map((field) => (
                                    <div key={field.id} className="bg-white/5 p-4 rounded-2xl border border-white/10">
                                        <div className="flex justify-between items-center mb-3">
                                            <span className="text-[10px] font-black text-white/30 uppercase">Feld #{field.id.slice(0, 4)}</span>
                                            <span className="text-[10px] font-black text-[#10b981] bg-[#10b981]/10 px-2 py-0.5 rounded-full">{field.size.toFixed(2)} ha</span>
                                        </div>
                                        <input
                                            type="text"
                                            value={field.name}
                                            onChange={(e) => updateImportedName(field.id, e.target.value)}
                                            className="w-full bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-white text-sm font-bold outline-none focus:border-[#10b981]"
                                        />
                                    </div>
                                ))}
                            </div>

                            <div className="sticky bottom-0 pt-8 pb-4 bg-[#2d2d2d]">
                                <button
                                    onClick={handleBulkSave}
                                    disabled={isPending}
                                    className="w-full bg-brand-emerald hover:bg-brand-emerald/90 text-white font-black uppercase tracking-widest py-4 rounded-xl shadow-2xl transition-all"
                                >
                                    {isPending ? 'Importiere...' : `${importedFields.length} Felder importieren`}
                                </button>
                                <button
                                    onClick={() => setIsReviewing(false)}
                                    className="w-full mt-4 text-white/40 text-xs font-bold hover:text-white transition-colors"
                                >
                                    Abbrechen
                                </button>
                            </div>
                        </div>
                    )}
                </div>

                {/* Bottom Instructions */}
                {!isReviewing && (
                    <div className="p-8 pt-0">
                        <div className="text-[10px] space-y-3">
                            <div className="flex items-start gap-2 text-white/50">
                                <svg className="w-4 h-4 text-white flex-shrink-0" fill="currentColor" viewBox="0 0 24 24"><path d="M12 2C6.47 2 2 6.47 2 12s4.47 10 10 10 10-4.47 10-10S17.53 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8z" /></svg>
                                <p className="leading-relaxed">Nutze deine Maus zum Zeichnen oder Ändern der Feldgrenze</p>
                            </div>
                            <div className="pl-6 space-y-2 text-white/40 leading-[1.4]">
                                <p>Klicke mit der linken Taste auf die Karte, um einen neuen Wegpunkt hinzuzufügen.</p>
                                <p>Klicke zwei Mal mit der linken Taste oder klicke einmal auf den ersten Wegpunkt, um die Grenze zu schließen.</p>
                                <p>Halte die Maustaste auf einem Wegpunkt gedrückt, um diesen zu verschieben.</p>
                            </div>
                        </div>
                    </div>
                )}
            </aside>

            {/* Map Area */}
            <main className="flex-1 relative h-full">
                <MapWrapper
                    onSelectField={handleFieldSelect}
                    initialCenter={center}
                    drawing={!isReviewing}
                    featureCollection={isReviewing ? { type: 'FeatureCollection', features: importedFields.map(f => ({ type: 'Feature', geometry: f.geometry, properties: { name: f.name } })) } : undefined}
                />

                {/* Selection floating tag */}
                {selection && !isReviewing && (
                    <div className="absolute bottom-10 left-10 glass-dark px-6 py-3 rounded-2xl border border-white/10 shadow-2xl flex items-center gap-6 animate-in slide-in-from-bottom-4">
                        <div>
                            <p className="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-0.5">Größe</p>
                            <p className="text-xl font-black text-white">{selection.size.toFixed(2)} ha</p>
                        </div>
                    </div>
                )}
            </main>
        </div>
    );
}
