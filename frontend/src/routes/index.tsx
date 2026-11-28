import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { api, unwrap } from "@/api/client";

export const Route = createFileRoute("/")({
  component: Home,
});

function Home() {
  const health = useQuery({
    queryKey: ["health"],
    queryFn: () => unwrap(api.GET("/health")),
  });

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-bold">This week</h1>
      <p className="text-sm text-muted-foreground">
        Backend status:{" "}
        {health.isLoading ? "checking…" : health.isError ? "unreachable" : health.data?.status}
      </p>
      <Button onClick={() => health.refetch()} disabled={health.isFetching}>
        {health.isFetching ? "Checking…" : "Recheck backend"}
      </Button>
    </div>
  );
}
