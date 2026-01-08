import { redirect } from "next/navigation";
import prisma from "@/lib/prisma";
import AddFieldForm from "@/components/farms/AddFieldForm";
import Link from "next/link";

export default async function AddFieldPage({ params }: { params: Promise<{ id: string }> }) {
    const { id } = await params;
    const farm = await prisma.farm.findUnique({ where: { id } });

    if (!farm) {
        redirect("/farms");
    }

    return (
        <AddFieldForm farmId={id} farmAddress={farm.address || farm.name} />
    );
}


