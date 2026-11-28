import { useEffect } from "react";
import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { buttonVariants } from "@/components/ui/button";
import { api, unwrap } from "@/api/client";

export const Route = createFileRoute("/invite/$token")({
  component: InvitePage,
});

function InvitePage() {
  const { token } = Route.useParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const me = useQuery({
    queryKey: ["me"],
    queryFn: () => unwrap(api.GET("/api/me")),
    retry: false,
  });

  const accept = useMutation({
    mutationFn: () =>
      unwrap(api.POST("/api/household/invites/{token}/accept", { params: { path: { token } } })),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["me"] });
      navigate({ to: "/" });
    },
  });

  useEffect(() => {
    if (me.data && accept.isIdle) {
      accept.mutate();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [me.data]);

  if (me.isLoading) {
    return <p className="text-sm text-muted-foreground">Loading…</p>;
  }

  if (me.isError) {
    return (
      <div className="flex flex-col gap-4">
        <h1 className="text-xl font-bold">You've been invited to Shio</h1>
        <p className="text-sm text-muted-foreground">
          Sign in with Google to join your partner's household.
        </p>
        <a className={buttonVariants()} href={`/api/auth/google/login?invite_token=${token}`}>
          Sign in with Google
        </a>
      </div>
    );
  }

  if (accept.isError) {
    return (
      <p className="text-sm text-destructive">
        This invite is invalid, expired, or already used.
      </p>
    );
  }

  return <p className="text-sm text-muted-foreground">Joining household…</p>;
}
