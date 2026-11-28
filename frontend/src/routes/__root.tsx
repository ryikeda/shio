import { createRootRoute, Outlet } from "@tanstack/react-router";

export const Route = createRootRoute({
  component: () => (
    <div className="min-h-screen bg-background text-foreground">
      <header className="border-b border-border px-6 py-4">
        <span className="text-lg font-semibold tracking-tight">🧂 Shio</span>
      </header>
      <main className="mx-auto w-full max-w-md px-6 py-8">
        <Outlet />
      </main>
    </div>
  ),
});
