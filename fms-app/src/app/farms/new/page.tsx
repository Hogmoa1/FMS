import { createFarm } from "@/app/actions/farms";
import Link from "next/link";

export default function NewFarmPage() {
    return (
        <div className="min-h-screen bg-[#2d2d2d] flex flex-col items-center py-20 px-6">
            <div className="max-w-2xl w-full animate-in fade-in slide-in-from-bottom-4 duration-700">
                <div className="mb-12 text-center">
                    <Link href="/farms" className="inline-flex items-center gap-3 text-[#10b981] font-black mb-8 hover:translate-x-[-6px] transition-all group">
                        <svg className="w-6 h-6 group-hover:scale-110 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M10 19l-7-7m0 0l7-7m-7 7h18" /></svg>
                        <span className="text-xl uppercase tracking-widest">Zurück</span>
                    </Link>
                    <h1 className="text-7xl font-black text-white tracking-tighter mb-4">Neuer Betrieb</h1>
                    <p className="text-white/40 font-bold text-xl">Erfasse die Stammdaten deines Hofes.</p>
                </div>

                <div className="bg-[#3d3d3d] rounded-[3rem] p-12 shadow-2xl border border-white/5">
                    <form action={createFarm} className="space-y-10">
                        <div className="space-y-4">
                            <label className="text-xs font-black text-white/30 ml-1 uppercase tracking-[0.2em]">Name des Betriebs</label>
                            <input
                                name="name"
                                type="text"
                                required
                                placeholder="z.B. Biohof Sonnenseite"
                                className="w-full p-6 bg-white/5 border-2 border-white/5 rounded-[1.5rem] focus:border-[#10b981] text-white outline-none transition-all text-xl font-bold placeholder:text-white/10"
                            />
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                            <div className="space-y-4">
                                <label className="text-xs font-black text-white/30 ml-1 uppercase tracking-[0.2em]">LFBIS Nummer</label>
                                <input
                                    name="lfbIs"
                                    type="text"
                                    placeholder="7-stellig"
                                    className="w-full p-6 bg-white/5 border-2 border-white/5 rounded-[1.5rem] focus:border-[#10b981] text-white outline-none transition-all text-xl font-bold placeholder:text-white/10"
                                />
                            </div>
                            <div className="space-y-4">
                                <label className="text-xs font-black text-white/30 ml-1 uppercase tracking-[0.2em]">Ort / PLZ</label>
                                <input
                                    name="address"
                                    type="text"
                                    placeholder="PLZ Ort"
                                    className="w-full p-6 bg-white/5 border-2 border-white/5 rounded-[1.5rem] focus:border-[#10b981] text-white outline-none transition-all text-xl font-bold placeholder:text-white/10"
                                />
                            </div>
                        </div>

                        <button
                            type="submit"
                            className="w-full py-7 rounded-[2rem] bg-[#10b981] text-white text-2xl font-black shadow-2xl hover:bg-[#0da371] transition-all mt-6 transform hover:scale-[1.02] active:scale-[0.98] uppercase tracking-widest"
                        >
                            Betrieb erstellen
                        </button>
                    </form>
                </div>
            </div>
        </div>
    );
}
