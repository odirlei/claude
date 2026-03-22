import { getServerSession } from "next-auth";
import { authOptions } from "@/lib/auth";
import { redirect } from "next/navigation";
import { SignOutButton } from "./sign-out-button";

export default async function DashboardPage() {
  const session = await getServerSession(authOptions);

  if (!session) {
    redirect("/login");
  }

  return (
    <main className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm px-6 py-4 flex justify-between items-center">
        <h1 className="text-xl font-bold text-gray-800">Dashboard</h1>
        <div className="flex items-center gap-4">
          <span className="text-sm text-gray-600">{session.user?.email}</span>
          <SignOutButton />
        </div>
      </nav>

      <div className="max-w-4xl mx-auto px-6 py-10">
        <div className="bg-white rounded-2xl shadow-md p-8">
          <h2 className="text-2xl font-bold text-gray-800 mb-2">
            Olá, {session.user?.name}! 👋
          </h2>
          <p className="text-gray-500 mb-6">Você está autenticado com sucesso.</p>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-blue-50 rounded-xl p-5">
              <p className="text-sm text-blue-600 font-medium">Nome</p>
              <p className="text-lg font-semibold text-gray-800 mt-1">
                {session.user?.name}
              </p>
            </div>
            <div className="bg-green-50 rounded-xl p-5">
              <p className="text-sm text-green-600 font-medium">E-mail</p>
              <p className="text-lg font-semibold text-gray-800 mt-1">
                {session.user?.email}
              </p>
            </div>
            <div className="bg-purple-50 rounded-xl p-5">
              <p className="text-sm text-purple-600 font-medium">Status</p>
              <p className="text-lg font-semibold text-gray-800 mt-1">
                ✅ Ativo
              </p>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
