'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

interface SidebarProps {
    title: string;
    children: React.ReactNode;
    footer?: React.ReactNode;
    activeCategory?: 'fields' | 'measures' | 'planning';
    onCategoryChange?: (category: 'fields' | 'measures' | 'planning') => void;
}

export default function TerraSidebar({ title, children, footer, activeCategory = 'fields', onCategoryChange }: SidebarProps) {
    const pathname = usePathname();

    return (
        <aside className="w-[380px] bg-[#2d2d2d] text-white flex flex-col h-full border-r border-white/5 shadow-2xl z-50">
            {/* Header / Logo */}
            <div className="p-8 pb-6">
                <Link href="/" className="flex items-center gap-3 group">
                    <div className="w-10 h-10 bg-brand-emerald rounded-xl flex items-center justify-center shadow-lg group-hover:scale-105 transition-all">
                        <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                        </svg>
                    </div>
                    <span className="text-2xl font-black tracking-tighter text-white">FMS</span>
                </Link>
            </div>

            {/* Sidebar Title / Action Header */}
            <div className="px-8 py-4">
                <div className="flex items-center justify-between mb-6">
                    <h2 className="text-sm font-black uppercase tracking-[0.2em] text-gray-300">{title}</h2>
                    <button className="text-gray-400 hover:text-white transition-colors">
                        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 4.5h18M6.75 9.5h10.5M10.5 14.5h3.5" />
                        </svg>
                    </button>
                </div>

                {/* Category Switcher */}
                <div className="flex p-1 bg-white/5 rounded-xl border border-white/5 mb-4">
                    <button
                        onClick={() => onCategoryChange?.('fields')}
                        className={`flex-1 py-2 text-[10px] font-black uppercase tracking-wider rounded-lg transition-all ${activeCategory === 'fields' ? 'bg-white/10 text-white shadow-sm' : 'text-gray-400 hover:text-white'}`}
                    >
                        Felder
                    </button>
                    <button
                        onClick={() => onCategoryChange?.('measures')}
                        className={`flex-1 py-2 text-[10px] font-black uppercase tracking-wider rounded-lg transition-all ${activeCategory === 'measures' ? 'bg-white/10 text-white shadow-sm' : 'text-gray-400 hover:text-white'}`}
                    >
                        Daten
                    </button>
                    <button
                        onClick={() => onCategoryChange?.('planning')}
                        className={`flex-1 py-2 text-[10px] font-black uppercase tracking-wider rounded-lg transition-all ${activeCategory === 'planning' ? 'bg-white/10 text-white shadow-sm' : 'text-gray-400 hover:text-white'}`}
                    >
                        Planung
                    </button>
                </div>
            </div>

            {/* Main Content */}
            <div className="flex-1 overflow-y-auto px-6 py-2 custom-scrollbar">
                {children}
            </div>

            {/* Footer / Bottom Actions */}
            {footer && (
                <div className="p-6 border-t border-white/5">
                    {footer}
                </div>
            )}
        </aside>
    );
}

export function SidebarItem({
    name,
    subtitle,
    shape,
    active,
    onClick
}: {
    name: string;
    subtitle: string;
    shape?: React.ReactNode;
    active?: boolean;
    onClick?: () => void;
}) {
    return (
        <div
            onClick={onClick}
            className={`
                group mb-3 p-4 rounded-2xl flex items-center gap-4 cursor-pointer transition-all duration-200
                ${active ? 'bg-[#10b981] text-white shadow-xl' : 'bg-[#3d3d3d] hover:bg-[#4d4d4d] text-gray-200'}
            `}
        >
            <div className={`w-14 h-14 rounded-xl flex items-center justify-center ${active ? 'bg-white/20' : 'bg-white/5'}`}>
                {shape || (
                    <svg className={`w-8 h-8 ${active ? 'text-white' : 'text-gray-300'}`} fill="currentColor" viewBox="0 0 24 24">
                        <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" />
                    </svg>
                )}
            </div>
            <div className="flex-1 min-w-0">
                <h3 className="font-bold truncate leading-none mb-1">{name}</h3>
                <p className={`text-xs font-medium ${active ? 'text-white/80' : 'text-gray-300'}`}>{subtitle}</p>
            </div>
            <button className={`${active ? 'text-white' : 'text-gray-300'} opacity-0 group-hover:opacity-100 transition-opacity`}>
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2.5" d="M12 5v.01M12 12v.01M12 19v.01M12 6a1 1 0 110-2 1 1 0 010 2zm0 7a1 1 0 110-2 1 1 0 010 2zm0 7a1 1 0 110-2 1 1 0 010 2z" />
                </svg>
            </button>
        </div>
    );
}
