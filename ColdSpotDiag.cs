// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.

// Self test of the Ghost Cold Spots (HW_P18_DIAG=coldspot), steps for P18Diag.

using System.Linq;
using UnityEngine;

namespace UnknownsHalloween {
    internal static partial class P18Diag {
        private static float FreeRun(Vector2 from, Vector2 dir, float max) {
            float best = max;
            try {
                foreach (var h in Physics2D.CircleCastAll(from, 0.3f, dir, max, Constants.ShipAndObjectsMask))
                    if (h.collider != null && !h.collider.isTrigger && h.distance > 0.01f && h.distance < best) best = h.distance;
            } catch { }
            return best;
        }

        private static (Vector2 start, Vector2 dir, float len) FreeLine(Vector2 home) {
            var dirs = new[] { Vector2.right, Vector2.left, Vector2.up, Vector2.down, new Vector2(0.71f, 0.71f), new Vector2(-0.71f, 0.71f), new Vector2(0.71f, -0.71f), new Vector2(-0.71f, -0.71f) };
            Vector2 bestStart = home, dir = Vector2.right; float bestLen = -1f;
            foreach (var probe in new[] { home, home + new Vector2(0f, -2f), home + new Vector2(0f, 2f), home + new Vector2(2f, 0f), home + new Vector2(-2f, 0f) })
                foreach (var d in dirs) {
                    float len = FreeRun(probe, d, 5f);
                    if (len > bestLen) { bestLen = len; dir = d; bestStart = probe; }
                }
            return (bestStart, dir, bestLen);
        }

        static partial void FeatureSteps(PlayerControl lp, Vector2 home) {
            if (Mode != "coldspot") return;
            PlayerControl dummy = null, corpse = null;
            Vector2 dir = Vector2.right, start = home, perp = Vector2.up, spotAt = home;
            Vector2 p0 = Vector2.zero; float t0 = 0f, free = 0f;
            Add(0.2f, () => {
                ColdSpot.DiagForce = true;
                var ds = Dummies(lp);
                dummy = ds.FirstOrDefault();
                corpse = ds.Skip(1).FirstOrDefault();
                float len;
                (start, dir, len) = FreeLine(home);
                perp = new Vector2(-dir.y, dir.x);
                spotAt = start + dir * 2.2f;
                Log(System.FormattableString.Invariant($"coldspot: start {start.x:F2},{start.y:F2}, dir {dir.x:F2},{dir.y:F2}, free {len:F1} u, dummy {(dummy != null ? dummy.Data.PlayerName : "none")}, corpse {(corpse != null ? corpse.Data.PlayerName : "none")}"));
                SnapFeet(lp, start);
                if (dummy != null) SnapFeet(dummy, start + perp * 3f);
                if (corpse != null) SnapFeet(corpse, start - perp * 3f);
            });
            // 1) alive: no button
            Add(0.6f, () => Check(ColdSpot.Button != null && !ColdSpot.Button.HasButton(), "a living player has no CHILL button"));
            Add(0.1f, () => { if (corpse != null) corpse.MurderPlayer(corpse, MurderResultFlags.Succeeded); });
            // 2) dead: the button, placing rules
            Add(0.4f, () => lp.Die(DeathReason.Exile, false));
            Add(0.8f, () => {
                Check(ColdSpot.Button.HasButton() && ColdSpot.Button.actionButton != null && ColdSpot.Button.actionButton.gameObject.activeSelf, "the ghost sees the CHILL button");
                if (dummy != null) {
                    var why = ColdSpot.Blocked(dummy.GetTruePosition() + new Vector2(0.4f, 0f));
                    Check(why != null && why.Contains("living"), $"not on a living player's feet ({why})");
                }
                if (corpse != null) {
                    var why = ColdSpot.Blocked(start - perp * 1.6f);
                    Check(why != null && why.Contains("body"), $"not next to a body ({why})");
                }
                SnapFeet(lp, spotAt);
            });
            Add(0.4f, () => {
                Check(ColdSpot.Blocked(lp.GetTruePosition()) == null, "free spot on the walking line may be chilled");
                ColdSpot.Button.Timer = -1f;
                ColdSpot.Button.onClickEvent();
                Check(ColdSpot.spots.Count == 1 && ColdSpot.placedThisRound == 1 && ColdSpot.Button.Timer > 1f,
                    $"click leaves a cold spot ({ColdSpot.spots.Count} spots, {ColdSpot.placedThisRound} placed, cooldown {ColdSpot.Button.Timer:F0} s)");
            });
            Add(0.8f, () => Shot("coldspot_1_ghost_forming"));
            // 3) a living dummy walks through the formed spot and shivers, once
            Add(1.4f, () => {
                Check(ColdSpot.Chills == 0, "nobody shivered while the spot formed");
                if (dummy != null) SnapFeet(dummy, spotAt + new Vector2(0.15f, 0.05f));
            });
            Add(0.3f, () => Check(dummy != null && ColdSpot.Chills == 1 && ColdSpot.Breathing(dummy.PlayerId), $"the dummy shivers ({ColdSpot.LastChill})"));
            Add(0.9f, () => Shot("coldspot_2_breath"));
            Add(0.2f, () => { if (dummy != null) SnapFeet(dummy, spotAt + perp * 2f); });
            Add(0.3f, () => { if (dummy != null) SnapFeet(dummy, spotAt); });
            Add(0.3f, () => {
                Check(ColdSpot.Chills == 1, $"the same spot chills a player only once ({ColdSpot.Chills})");
                if (dummy != null) SnapFeet(dummy, start + perp * 3f);
            });
            // 4) the local player alive again walks into a spot of another ghost: frost on the screen, slower with the option
            Add(0.3f, () => {
                ColdSpot.Reset();
                lp.Revive();
                ColdSpot.DiagSlow = true;
                SnapFeet(lp, start);
                ColdSpot.ApplyPlace(dummy != null ? dummy.PlayerId : (byte)9, 77, spotAt);
            });
            Add(2.3f, () => {
                Check(!ColdSpot.Button.HasButton(), "alive again: no button");
                ColdSpotDiagWalk.Dir = dir; ColdSpotDiagWalk.Active = true;
                p0 = lp.GetTruePosition(); t0 = Time.time;
            });
            Add(0.35f, () => { free = (lp.GetTruePosition() - p0).magnitude / (Time.time - t0); Log($"free speed {free:F2} u/s"); });
            Add(0.55f, () => {
                Check(ColdSpot.Breathing(lp.PlayerId) && Time.time < ColdSpot.frostUntil && Time.time < ColdSpot.localSlowUntil, $"walking into the spot chills me ({ColdSpot.LastChill})");
                p0 = lp.GetTruePosition(); t0 = Time.time;
            });
            Add(0.3f, () => Shot("coldspot_3_frost"));
            Add(0.4f, () => {
                float slow = (lp.GetTruePosition() - p0).magnitude / (Time.time - t0);
                Check(free > 1f && slow < free * 0.9f && slow > free * 0.6f, $"chilled speed {slow:F2} u/s vs free {free:F2} u/s");
                ColdSpotDiagWalk.Active = false;
            });
            Add(ColdSpot.SlowTime, () => {
                Check(Time.time >= ColdSpot.localSlowUntil && Time.time >= ColdSpot.frostUntil, "the chill wears off");
                ColdSpotDiagWalk.Dir = -dir; ColdSpotDiagWalk.Active = true;
                p0 = lp.GetTruePosition(); t0 = Time.time;
            });
            Add(0.4f, () => {
                float sp = (lp.GetTruePosition() - p0).magnitude / (Time.time - t0);
                ColdSpotDiagWalk.Active = false;
                Check(sp > free * 0.93f, $"full speed again ({sp:F2} u/s)");
                ColdSpot.DiagSlow = false;
            });
            // 5) the limit per round (2 by default; one was used above), a meeting gives them back
            Add(0.3f, () => {
                ColdSpot.Reset();
                lp.Die(DeathReason.Exile, false);
                SnapFeet(lp, start + dir * 3.4f);
            });
            Add(0.5f, () => {
                ColdSpot.Button.Timer = -1f;
                ColdSpot.Button.onClickEvent();
                Check(ColdSpot.placedThisRound == 2 && ColdSpot.spots.Count == 1, $"second spot ({ColdSpot.placedThisRound} placed)");
                SnapFeet(lp, start + dir * 4.6f);
            });
            Add(0.3f, () => {
                var why = ColdSpot.Blocked(lp.GetTruePosition());
                ColdSpot.Button.Timer = -1f;
                ColdSpot.Button.onClickEvent();
                Check(why != null && why.Contains("left") && ColdSpot.spots.Count == 1, $"no third spot this round ({why}, {ColdSpot.spots.Count} spots)");
                ColdSpot.Reset(); ColdSpot.placedThisRound = 0;      // what MeetingHud.Start does
                Check(ColdSpot.spots.Count == 0 && ColdSpot.Blocked(lp.GetTruePosition()) == null, "a meeting melts the spots and gives them back");
            });
            // 6) option off: no button
            Add(0.3f, () => { ColdSpot.DiagForce = false; try { ColdSpot.On.selection = 0; } catch { } });
            Add(0.5f, () => {
                Check(!ColdSpot.Button.HasButton(), "option off: no button for the ghost");
                try { ColdSpot.On.selection = 1; } catch { }
            });
            // 7) the slot: the Poltergeist ghost has its own buttons on the lower row
            Add(0.3f, () => {
                ColdSpot.DiagForce = true;
                UnknownsCollection.Poltergeist.poltergeist = lp;
                UnknownsCollection.Poltergeist.active = true;
            });
            Add(1.0f, () => CheckSlot(ColdSpot.Button, "Poltergeist"));
            Add(0.2f, () => Shot("coldspot_4_slot_poltergeist"));
            Add(0.3f, () => {
                UnknownsCollection.Poltergeist.poltergeist = null;
                UnknownsCollection.Poltergeist.active = false;
                ColdSpot.DiagForce = false;
                lp.Revive();
            });
        }
    }
}
