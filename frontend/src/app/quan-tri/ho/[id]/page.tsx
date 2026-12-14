// Chi tiết hộ (FR-ADM-03, 04, 07)
import { HouseholdDetail } from "@/features/admin/components/HouseholdDetail";
import { households } from "@/features/admin/mock-data";

export function generateStaticParams() {
  return households.map((h) => ({ id: h.id }));
}

export default async function HouseholdDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <HouseholdDetail id={id} />;
}
