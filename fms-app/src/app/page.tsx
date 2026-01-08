import Link from "next/link";

export default function LandingPage() {
  return (
    <div className="min-h-[calc(100vh-80px)] bg-brand-honeydew relative overflow-hidden flex flex-col items-center justify-center px-6">
      {/* Abstract Background Shapes */}
      <div className="absolute top-0 right-0 w-[600px] h-[600px] bg-brand-emerald/10 rounded-full -mr-64 -mt-64 animate-pulse"></div>
      <div className="absolute bottom-0 left-0 w-[400px] h-[400px] bg-brand-emerald/5 rounded-full -ml-32 -mb-32"></div>

      <div className="relative z-10 text-center max-w-4xl space-y-10 animate-in fade-in zoom-in-95 duration-1000">
        <div className="inline-block px-4 py-2 bg-brand-emerald/10 text-brand-forest rounded-full font-bold text-sm tracking-widest uppercase mb-4">
          Smart Farming Ecosystem
        </div>

        <h1 className="text-7xl md:text-8xl font-black text-brand-forest leading-[1.1] tracking-tighter">
          Verwalte deinen <br /> <span className="text-brand-emerald italic">Hof</span> effizient.
        </h1>

        <p className="text-xl md:text-2xl text-brand-forest/70 font-medium max-w-2xl mx-auto leading-relaxed">
          Moderne Schlagkartei, GIS-Integration und ÖPUL-konforme Dokumentation in einem intuitiven Dashboard.
        </p>

        <div className="flex flex-col md:flex-row gap-6 justify-center pt-8">
          <Link
            href="/farms"
            className="px-12 py-6 bg-brand-forest text-white text-xl font-bold rounded-[2rem] shadow-premium hover:shadow-2xl hover:scale-105 transition-all group"
          >
            Loslegen
            <span className="ml-3 group-hover:translate-x-2 transition-transform inline-block">&rarr;</span>
          </Link>

          <div className="flex -space-x-4 items-center justify-center scale-125 md:ml-8">
            <div className="w-10 h-10 rounded-full border-4 border-white bg-green-200"></div>
            <div className="w-10 h-10 rounded-full border-4 border-white bg-green-300"></div>
            <div className="w-10 h-10 rounded-full border-4 border-white bg-green-400"></div>
            <span className="ml-8 text-brand-forest font-bold">+500 Landwirte</span>
          </div>
        </div>
      </div>
    </div>
  );
}
