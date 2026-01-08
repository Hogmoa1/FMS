'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

export default function Header() {
    const pathname = usePathname();

    return (
        <header className="sticky top-0 z-[5000] w-full border-b border-brand-emerald/10 bg-white/70 backdrop-blur-xl">
            <div className="container mx-auto px-6 h-20 flex justify-between items-center">
                <Link href="/" className="flex items-center gap-2 group">
                    <div className="w-10 h-10 bg-brand-emerald rounded-xl flex items-center justify-center shadow-soft group-hover:rotate-12 transition-soft">
                        <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" /></svg>
                    </div>
                    <span className="text-2xl font-black text-brand-forest tracking-tighter">FMS <span className="text-brand-emerald">AUSTRIA</span></span>
                </Link>

                <nav>
                    <ul className="flex items-center gap-2">
                        <li>
                            <Link
                                href="/farms"
                                className={`px-6 py-2 rounded-xl font-bold transition-soft ${pathname === '/farms' ? 'bg-brand-emerald text-white shadow-soft' : 'text-brand-forest hover:bg-brand-honeydew'}`}
                            >
                                Höfe
                            </Link>
                        </li>
                    </ul>
                </nav>
            </div>
        </header>
    );
}
