import SigninForm from "@/components/auth/SigninForm";

export default function SigninPage() {
  return (
    <main className="min-h-screen bg-[#09090b] flex flex-col items-center justify-center p-6">
      <div className="mb-8 text-center">
        <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-indigo-500">
          Sign in
        </h1>
        <p className="text-zinc-500 mt-2 text-sm">Welcome back to NexusAI</p>
      </div>
      <SigninForm />
    </main>
  );
}
