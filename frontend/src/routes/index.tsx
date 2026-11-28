import { createFileRoute } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useForm } from "@tanstack/react-form";
import { useState } from "react";
import { Button, buttonVariants } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { api, unwrap } from "@/api/client";

export const Route = createFileRoute("/")({
  component: Home,
});

function Home() {
  const me = useQuery({
    queryKey: ["me"],
    queryFn: () => unwrap(api.GET("/api/me")),
    retry: false,
  });

  if (me.isLoading) {
    return <p className="text-sm text-muted-foreground">Loading…</p>;
  }

  if (me.isError) {
    return (
      <div className="flex flex-col gap-4">
        <h1 className="text-2xl font-bold">Shio</h1>
        <p className="text-sm text-muted-foreground">
          Plan the week's dinners together, shop once, stop the daily store runs.
        </p>
        <a className={buttonVariants()} href="/api/auth/google/login">
          Sign in with Google
        </a>
      </div>
    );
  }

  if (!me.data) return null;
  const { user, household } = me.data;

  return (
    <div className="flex flex-col gap-8">
      <div>
        <h1 className="text-2xl font-bold">{household.name}</h1>
        <p className="text-sm text-muted-foreground">
          Signed in as {user.name} ({user.email})
        </p>
      </div>
      <InviteForm />
      <LogoutButton />
    </div>
  );
}

function InviteForm() {
  const [inviteLink, setInviteLink] = useState<string | null>(null);
  const invite = useMutation({
    mutationFn: (email: string) => unwrap(api.POST("/api/household/invites", { body: { email } })),
    onSuccess: (result) => setInviteLink(result.invite_link),
  });

  const form = useForm({
    defaultValues: { email: "" },
    onSubmit: async ({ value }) => {
      await invite.mutateAsync(value.email);
    },
  });

  return (
    <div className="flex flex-col gap-2">
      <h2 className="text-sm font-semibold">Invite your partner</h2>
      <form
        className="flex gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          e.stopPropagation();
          form.handleSubmit();
        }}
      >
        <form.Field name="email">
          {(field) => (
            <div className="flex-1">
              <Label htmlFor="invite-email" className="sr-only">
                Partner's email
              </Label>
              <Input
                id="invite-email"
                type="email"
                placeholder="partner@example.com"
                value={field.state.value}
                onChange={(e) => field.handleChange(e.target.value)}
              />
            </div>
          )}
        </form.Field>
        <form.Subscribe selector={(state) => state.isSubmitting}>
          {(isSubmitting) => (
            <Button type="submit" disabled={isSubmitting}>
              Send invite
            </Button>
          )}
        </form.Subscribe>
      </form>
      {inviteLink && (
        <p className="text-xs text-muted-foreground break-all">
          Invite link: <span className="font-mono">{inviteLink}</span>
        </p>
      )}
      {invite.isError && (
        <p className="text-xs text-destructive">Couldn't send the invite. Try again.</p>
      )}
    </div>
  );
}

function LogoutButton() {
  const queryClient = useQueryClient();
  const logout = useMutation({
    mutationFn: () => unwrap(api.POST("/api/auth/logout")),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["me"] }),
  });

  return (
    <Button variant="outline" onClick={() => logout.mutate()} disabled={logout.isPending}>
      Sign out
    </Button>
  );
}
