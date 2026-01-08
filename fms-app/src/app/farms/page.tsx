import { getFarms, deleteFarm } from "@/app/actions/farms";
import Link from "next/link";

export default async function FarmsPage() {
    const farms = await getFarms();

    return (
        <div className="bg-[#2d2d2d] min-h-screen text-white">
            <div className="max-w-6xl mx-auto px-6 py-16">
                <div className="flex justify-between items-end mb-16">
                    <div>
                        <h1 className="text-7xl font-black text-white tracking-tighter mb-4">Deine Höfe</h1>
                        <p className="text-white/40 font-bold text-xl tracking-tight">Verwalte deine landwirtschaftlichen Betriebe.</p>
                    </div>
                    <Link
                        href="/farms/new"
                        className="bg-[#10b981] text-white px-10 py-5 rounded-[1.5rem] shadow-2xl hover:bg-[#0da371] hover:scale-105 transition-all font-black flex items-center gap-3 text-xl tracking-tight"
                    >
                        <svg className="w-7 h-7" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M12 4v16m8-8H4" /></svg>
                        Neuer Hof
                    </Link>
                </div>

                {farms.length === 0 ? (
                    <div className="bg-white/5 rounded-[2.5rem] p-20 text-center border-2 border-dashed border-white/5 shadow-2xl animate-in fade-in zoom-in duration-500">
                        <div className="w-24 h-24 bg-[#10b981]/10 rounded-full flex items-center justify-center mx-auto mb-8">
                            <svg className="w-12 h-12 text-[#10b981]" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" /></svg>
                        </div>
                        <h3 className="text-3xl font-black text-white mb-3">Noch kein Hof eingetragen</h3>
                        <p className="text-white/40 text-lg mb-10 max-w-sm mx-auto font-medium">Lege deinen ersten Betrieb an, um Felder zu kartieren und Bewirtschaftungen zu erfassen.</p>
                        <Link href="/farms/new" className="text-[#10b981] text-xl font-black hover:underline underline-offset-8">Jetzt starten &rarr;</Link>
                    </div>
                ) : (
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-2 gap-10 animate-in slide-in-from-bottom-8 duration-700">
                        {farms.map((farm) => (
                            <div key={farm.id} className="group relative bg-[#3d3d3d] rounded-[2.5rem] p-10 shadow-2xl border border-white/5 hover:border-[#10b981]/30 transition-all duration-300 flex flex-col justify-between overflow-hidden">
                                {/* Visual Accent */}
                                <div className="absolute top-0 right-0 w-32 h-32 bg-[#10b981]/5 rounded-full -mr-12 -mt-12 group-hover:bg-[#10b981]/10 transition-all"></div>

                                <div className="relative z-10">
                                    <div className="flex justify-between items-start mb-6">
                                        <h2 className="text-4xl font-black text-white group-hover:text-[#10b981] transition-colors leading-tight">{farm.name}</h2>
                                        <div className="flex gap-4">
                                            <Link href={`/farms/${farm.id}/edit`} className="p-2.5 text-white/20 hover:text-[#10b981] transition-colors">
                                                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" /></svg>
                                            </Link>
                                            <form action={async () => { 'use server'; await deleteFarm(farm.id); }}>
                                                <button className="p-2.5 text-white/20 hover:text-red-500 transition-colors">
                                                    <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" /></svg>
                                                </button>
                                            </form>
                                        </div>
                                    </div>

                                    <div className="space-y-4 mb-10">
                                        <p className="flex items-center gap-4 text-white/50 font-bold text-lg">
                                            <span className="w-6 h-6 flex items-center justify-center bg-white/5 rounded-lg text-xs text-[#10b981] font-black">#</span>
                                            LFBIS: <span className="text-white">{farm.lfbIs || '---'}</span>
                                        </p>
                                        <p className="flex items-center gap-4 text-white/50 font-bold text-lg">
                                            <svg className="w-6 h-6 text-white/20" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" /></svg>
                                            <span className="text-white">{farm.address || 'Keine Adresse'}</span>
                                        </p>
                                    </div>
                                </div>

                                <div className="relative z-10 flex gap-6 mt-4">
                                    <Link
                                        href={`/farms/${farm.id}`}
                                        className="flex-1 bg-white/5 text-white text-center py-5 rounded-[1.25rem] font-black text-lg hover:bg-[#10b981] hover:shadow-xl transition-all active:scale-[0.98]"
                                    >
                                        Details öffnen
                                    </Link>
                                    <Link
                                        href={`/farms/${farm.id}/add-field`}
                                        className="flex-1 bg-[#10b981]/10 text-[#10b981] text-center py-5 rounded-[1.25rem] font-black text-lg hover:bg-[#10b981] hover:text-white transition-all active:scale-[0.98]"
                                    >
                                        Karte
                                    </Link>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}
