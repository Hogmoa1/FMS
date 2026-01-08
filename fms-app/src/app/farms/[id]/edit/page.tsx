import prisma from "@/lib/prisma";
import { updateFarm } from "@/app/actions/farms";
import Link from "next/link";
import { redirect } from "next/navigation";

export default async function EditFarmPage({ params }: { params: Promise<{ id: string }> }) {
    const { id } = await params;
    const farm = await prisma.farm.findUnique({ where: { id } });

    if (!farm) {
        redirect("/farms");
    }

    const updateFarmWithId = updateFarm.bind(null, id);

    return (
        <div className="max-w-2xl mx-auto px-6 py-20 animate-in fade-in slide-in-from-bottom-4 duration-700">
            <div className="mb-10 text-center">
                <Link href={`/farms/${id}`} className="inline-flex items-center gap-2 text-brand-emerald font-bold mb-6 hover:translate-x-[-4px] transition-soft">
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M10 19l-7-7m0 0l7-7m-7 7h18" /></svg>
                    Zurück zur Ansicht
                </Link>
                <h1 className="text-5xl font-extrabold text-brand-forest tracking-tight">Betrieb bearbeiten</h1>
                <p className="text-gray-500 mt-4 font-medium text-lg">Ändere die Stammdaten deines Hofes.</p>
            </div>

            <div className="bg-white rounded-[2.5rem] p-10 shadow-premium border border-gray-100">
                <form action={updateFarmWithId} className="space-y-8">
                    <div className="space-y-3">
                        <label className="text-sm font-bold text-brand-forest ml-1 uppercase tracking-wider">Name des Betriebs</label>
                        <input
                            name="name"
                            type="text"
                            required
                            defaultValue={farm.name}
                            placeholder="z.B. Biohof Sonnenseite"
                            className="w-full p-5 bg-gray-50 border-none rounded-2xl focus:ring-2 focus:ring-brand-emerald outline-none transition-soft text-lg font-medium"
                        />
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div className="space-y-3">
                            <label className="text-sm font-bold text-brand-forest ml-1 uppercase tracking-wider">LFBIS Nummer</label>
                            <input
                                name="lfbIs"
                                type="text"
                                defaultValue={farm.lfbIs || ""}
                                placeholder="7-stellig"
                                className="w-full p-5 bg-gray-50 border-none rounded-2xl focus:ring-2 focus:ring-brand-emerald outline-none transition-soft text-lg font-medium"
                            />
                        </div>
                        <div className="space-y-3">
                            <label className="text-sm font-bold text-brand-forest ml-1 uppercase tracking-wider">Ort / PLZ</label>
                            <input
                                name="address"
                                type="text"
                                defaultValue={farm.address || ""}
                                placeholder="PLZ Ort"
                                className="w-full p-5 bg-gray-50 border-none rounded-2xl focus:ring-2 focus:ring-brand-emerald outline-none transition-soft text-lg font-medium"
                            />
                        </div>
                    </div>

                    <div className="flex gap-4">
                        <Link
                            href={`/farms/${id}`}
                            className="flex-1 py-6 rounded-[1.5rem] border border-gray-200 text-gray-400 text-xl font-bold text-center hover:bg-gray-50 transition-soft mt-4"
                        >
                            Abbrechen
                        </Link>
                        <button
                            type="submit"
                            className="flex-[2] py-6 rounded-[1.5rem] bg-brand-emerald text-white text-xl font-bold shadow-soft hover:bg-brand-forest hover:shadow-xl transition-soft mt-4 transform hover:scale-[1.01] active:scale-[0.99]"
                        >
                            Speichern
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
}
