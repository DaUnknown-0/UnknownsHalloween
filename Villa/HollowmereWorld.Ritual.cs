// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
//
// HollowmereWorld.Ritual - das Pentagramm von Ravenhollow auch in Hollowmere Manor (User 2026-10-25: "an einem Ort, den du
// dir aussuchst"): in der Mitte des Seance Parlour auf dem runden Teppich (25.10.: der Seance-Tisch steht dafuer in der
// Nordwestecke; Welt 0 / 9,8, beide Kartengroessen). Ablauf wie auf dem
// Friedhof (GraveyardWorld.Ritual.cs): fuenf Kerzen an den Sternspitzen, lebende Spieler zuenden sie mit "LIGHT" an; brennen
// alle, ruft der Host den Daemon, der 6,66 s in der Mitte steht, und wer ab 2 s im inneren Kreis steht, stirbt (Szene "demon",
// "The Demon" in der Rollenzeile, kein Erstkill-Schild, kein Bait-Bericht: die Patches und Opferliste des Friedhofs).
//
// Platz: 85 % des Friedhofssterns, damit die obere Kerze das Baerenfell vor dem Kamin nicht beruehrt. Der Stern ist hier
// keine Bodentextur, sondern ein zur Laufzeit gemaltes Bodenbild (Kreidekreis in getrocknetem Blut).
// RPC: Modul 236, Sub 30 Kerze (jeder -> alle), 31 Ritual (Host -> alle), 32 Opfer (Host -> alle).

using System;
using System.Linq;
using Hazel;
using TheOtherRoles;
using UnityEngine;
using UnknownsAtlas;
using UnknownsCollection;
using Object = UnityEngine.Object;

namespace UnknownsHalloween;

using UnknownsHalloween.Fast; // Time, Mathf, Vector2 ... of UnityMath.cs / UnityFast.cs win over UnityEngine

internal sealed partial class HollowmereWorld
{
    internal const byte SubRitualFirst = 30;
    private const byte SubRitualCandle = 30;       // [kerze]    jeder -> alle
    private const byte SubRitualStart = 31;        // -          Host -> alle
    private const byte SubRitualVictim = 32;       // [spieler]  Host -> alle, vor dem Kill

    private static readonly UnityEngine.Vector2 RitualCenter = new(0f, 9.8f);      // read by name (DuoTest)
    private static readonly Vector2 RitualAt = RitualCenter;
    private const float RitualScale = 0.85f;
    private const float StarRx = 1.52f * RitualScale, StarRy = 1.216f * RitualScale;   // Sternspitzen
    private const float KillRx = 1.1f * RitualScale, KillRy = 0.88f * RitualScale;     // Todeszone (innerer Kreis)
    private const float RitualSecs = 6.66f;
    private const float KillFrom = 2.0f;
    private const float RitualCandleReach = 0.9f;
    private const float RitualPpm = 160f;

    private readonly Vector2[] _ritualCandlePos = new Vector2[5];
    private readonly SpriteRenderer[] _ritualCandleSr = new SpriteRenderer[5];
    private readonly SpriteRenderer[] _ritualCandleGlow = new SpriteRenderer[5];
    private readonly bool[] _ritualLit = new bool[5];
    private SpriteRenderer _demonSr, _ritualFloorGlow;
    private Transform _ritualRoot;
    private float _ritualStart = -1f, _nextRitualKill;
    private bool _ritualMeeting, _ritualErrorLogged;
    private static Sprite _pentagramSprite;

    // ------------------------------------------------------------------ Aufbau

    private void RitualBuild()
    {
        GraveyardWorld.LoadArt();
        GraveyardWorld.DemonVictims.Clear();                       // Opfer frueherer Runden (sonst "The Demon" an fremden Toden)
        // wie auf dem Friedhof: eigene Ebene auf Weltposition 0 und Massstab 1 (der worldRoot haengt am Schiff)
        _ritualRoot = new GameObject("Hollowmere_Ritual").transform;
        _ritualRoot.SetParent(_root, false);
        var ls = _root.lossyScale;
        _ritualRoot.localScale = new Vector3(1f / ls.x, 1f / ls.y, 1f / ls.z);
        _ritualRoot.position = Vector3.zero;
        int layer = _root.gameObject.layer;

        var floor = new GameObject("RitualPentagram") { layer = layer };
        floor.transform.SetParent(_ritualRoot, false);
        floor.transform.localPosition = new Vector3(RitualAt.x, RitualAt.y, GraveyardWorld.AtlasMuseumBuilderFloorZ - 1.4f);
        floor.AddComponent<SpriteRenderer>().sprite = CircleArt("ritual_circle.png") ?? (_pentagramSprite ??= PaintPentagram());

        for (int k = 0; k < 5; k++)
        {
            float a = Mathf.PI / 2f + k * 2f * Mathf.PI * 2f / 5f;
            _ritualCandlePos[k] = RitualAt + new Vector2(StarRx * Mathf.Cos(a), StarRy * Mathf.Sin(a));
            var go = new GameObject($"RitualCandle_{k}") { layer = layer };
            go.transform.SetParent(_ritualRoot, false);
            go.transform.localPosition = new Vector3(_ritualCandlePos[k].x, _ritualCandlePos[k].y, GraveyardWorld.Depth(_ritualCandlePos[k].y));
            _ritualCandleSr[k] = go.AddComponent<SpriteRenderer>();
            _ritualCandleSr[k].sprite = GraveyardWorld._candleOff;
            _ritualLit[k] = false;
            if (GraveyardWorld._candleGlowSprite != null)
            {
                var g = new GameObject($"RitualCandleGlow_{k}") { layer = layer };
                g.transform.SetParent(go.transform, false);
                g.transform.localPosition = new Vector3(0f, 0.42f, 0.0001f);
                _ritualCandleGlow[k] = g.AddComponent<SpriteRenderer>();
                _ritualCandleGlow[k].sprite = GraveyardWorld._candleGlowSprite;
                g.SetActive(false);
            }
        }
        _ritualStart = -1f;
        _demonSr = _ritualFloorGlow = null;
        CircleBuild();                                             // HollowmereWorld.SummonAnim.cs
        SummonReset();                                             // HollowmereWorld.Summon.cs
    }

    private void RitualDestroy()
    {
        CloseBook();
        FigureFree();
        if (_ritualRoot != null) Object.Destroy(_ritualRoot.gameObject);
        _ritualRoot = null;
        _demonSr = _ritualFloorGlow = null;
    }

    // ------------------------------------------------------------------ Ablauf

    private void RitualTick()
    {
        if (!_ritualRoot.Alive()) return;
        float now = Time.time;
        bool meeting = MeetingHud.Instance.Alive() || ExileController.Instance.Alive();
        if (meeting && !_ritualMeeting)
        {
            for (int k = 0; k < 5; k++) SetRitualLit(k, false);
            EndRitual();
            _litOrder.Clear();
        }
        _ritualMeeting = meeting;
        SummonMeetingTick();
        SummonTick();
        CircleTick(now);
        BlessTick(now);
        var on = GraveyardWorld._candleOn;
        int fi = (int)(now * GraveyardWorld.Fps);
        for (int k = 0; k < 5; k++)
        {
            if (!_ritualLit[k]) continue;
            var (glow, wild) = SummonRunning ? CandleSummon(now, k) : (new Color(1f, 1f, 1f, 0.8f + 0.2f * Mathf.Sin(now * 9f + k * 1.7f)), 0);
            if (_ritualCandleSr[k].Alive() && on != null && on.Length > 0) _ritualCandleSr[k].SetSprite(on[(fi * (1 + wild) + k * 3) % on.Length]);
            if (_ritualCandleGlow[k].Alive()) _ritualCandleGlow[k].SetTint(glow);
        }
        if (SummonRunning) return;

        if (_ritualStart >= 0f)
        {
            float t = now - _ritualStart;
            AnimateDemon(t);
            if (AmHost && t >= KillFrom && t <= RitualSecs && now >= _nextRitualKill)
            {
                _nextRitualKill = now + 0.1f;
                HostRitualKill();
            }
            if (t > RitualSecs + (GraveyardWorld._sink?.Length ?? 0) / GraveyardWorld.Fps) EndRitual(true);
            return;
        }
        if (!meeting) OfferRitualCandle();
    }

    private void OfferRitualCandle()
    {
        var lp = PlayerControl.LocalPlayer;
        if (!lp.Alive() || !lp.Info().Alive() || lp.Info().IsDead) return;
        for (int k = 0; k < 5; k++)
        {
            if (_ritualLit[k] || !AtlasMaps.CanReach(_ritualCandlePos[k], RitualCandleReach)) continue;
            int idx = k;
            AtlasMaps.OfferUse("LIGHT", "task_villa_btn_candle.png", () => LightRitualLocal(idx));
            return;
        }
    }

    private void LightRitualLocal(int idx)
    {
        if (_ritualLit[idx] || _ritualStart >= 0f || SummonRunning) return;
        SetRitualLit(idx, true);
        if (AmHost && PlayerControl.LocalPlayer.Alive()) SummonCandleLit(idx, PlayerControl.LocalPlayer.PlayerId);
        SendRitual(SubRitualCandle, w => w.Write((byte)idx));
        HostCheckRitual();
    }

    private void SetRitualLit(int idx, bool lit)
    {
        if (idx < 0 || idx >= 5 || _ritualLit[idx] == lit) return;
        _ritualLit[idx] = lit;
        CircleLit(idx, lit);
        var on = GraveyardWorld._candleOn;
        if (_ritualCandleSr[idx].Alive()) _ritualCandleSr[idx].SetSprite(lit && on != null && on.Length > 0 ? on[0] : GraveyardWorld._candleOff);
        if (_ritualCandleGlow[idx].Alive()) _ritualCandleGlow[idx].SetOn(lit);
        if (lit)
        {
            float vol = 0f;
            try { var lp = PlayerControl.LocalPlayer; if (lp.Alive()) vol = Mathf.Clamp01(1f - Vector2.Distance(lp.TruePos(), _ritualCandlePos[idx]) / 9f); } catch { }
            if (vol > 0.02f) AtlasMaps.Sfx("click", 0.7f * vol);
        }
    }

    private void HostCheckRitual()
    {
        if (!AmHost || _ritualStart >= 0f || _ritualMeeting || SummonRunning || _ritualLit.Any(x => !x)) return;
        if (SummonMode != 2) { HostStartSummon(); return; }        // Beschwoerung (Summon.cs) statt des alten Daemons
        SendRitual(SubRitualStart, null);
        StartRitual();
    }

    private void StartRitual()
    {
        if (_ritualStart >= 0f || _ritualRoot == null) return;
        _ritualStart = Time.time;
        _nextRitualKill = 0f;
        int layer = _root.gameObject.layer;
        if (_ritualFloorGlow == null)
        {
            var g = new GameObject("RitualFloorGlow") { layer = layer };
            g.transform.SetParent(_ritualRoot, false);
            g.transform.localPosition = new Vector3(RitualAt.x, RitualAt.y, GraveyardWorld.AtlasMuseumBuilderFloorZ - 1.5f);
            g.transform.localScale = new Vector3(RitualScale, RitualScale, 1f);
            _ritualFloorGlow = g.AddComponent<SpriteRenderer>();
            _ritualFloorGlow.sprite = GraveyardWorld._floorGlowSprite;
        }
        if (_demonSr == null)
        {
            var d = new GameObject("RitualDemon") { layer = layer };
            d.transform.SetParent(_ritualRoot, false);
            var feet = RitualAt + new Vector2(0f, -0.25f * RitualScale);
            d.transform.localPosition = new Vector3(feet.x, feet.y, GraveyardWorld.Depth(feet.y));
            _demonSr = d.AddComponent<SpriteRenderer>();
        }
        _ritualFloorGlow.gameObject.SetActive(true);
        _demonSr.gameObject.SetActive(true);
        GraveyardWorld.PlayKnell(0.9f);
        AtlasMaps.Sfx("whoosh", 0.8f);
        HalloweenPlugin.Logger.LogInfo($"{LogPrefix} pentagram: all candles lit, the demon rises for {RitualSecs:F2} s");
    }

    private void AnimateDemon(float t)
    {
        if (!_demonSr.Alive()) return;
        var rise = GraveyardWorld._rise; var idle = GraveyardWorld._idle; var sink = GraveyardWorld._sink;
        Sprite s = null;
        int f = (int)(t * GraveyardWorld.Fps);
        int nRise = rise?.Length ?? 0, nSink = sink?.Length ?? 0;
        if (f < nRise) s = rise[f];
        else if (t <= RitualSecs) s = idle != null && idle.Length > 0 ? idle[(f - nRise) % idle.Length] : (nRise > 0 ? rise[nRise - 1] : null);
        else if (nSink > 0) s = sink[Mathf.Min(nSink - 1, (int)((t - RitualSecs) * GraveyardWorld.Fps))];
        _demonSr.SetSprite(s);
        if (_ritualFloorGlow.Alive())
        {
            float pulse = 0.75f + 0.25f * Mathf.Sin(t * 7f);
            float fade = t <= RitualSecs ? Mathf.Clamp01(t / 0.4f) : Mathf.Clamp01(1f - (t - RitualSecs) / 0.6f);
            _ritualFloorGlow.SetTint(new Color(1f, 1f, 1f, pulse * fade));
        }
    }

    private void EndRitual(bool candlesOut = false)
    {
        if (_ritualStart < 0f) return;
        _ritualStart = -1f;
        if (_demonSr != null) _demonSr.gameObject.SetActive(false);
        if (_ritualFloorGlow != null) _ritualFloorGlow.gameObject.SetActive(false);
        if (candlesOut)
        {
            for (int k = 0; k < 5; k++) SetRitualLit(k, false);
            AtlasMaps.Sfx("whoosh", 0.4f);
        }
    }

    private static bool InsideRitualCircle(Vector2 p)
    {
        float dx = (p.x - RitualAt.x) / KillRx, dy = (p.y - RitualAt.y) / KillRy;
        return dx * dx + dy * dy <= 1f;
    }

    // ------------------------------------------------------------------ Host: toeten

    private static void HostRitualKill()
    {
        foreach (var p in PlayerControl.AllPlayerControls.ToArray())
        {
            try
            {
                if (p == null || p.Data == null || p.Data.IsDead || p.Data.Disconnected || p.inVent) continue;
                if (!InsideRitualCircle(p.GetTruePosition())) continue;
                byte pid = p.PlayerId;
                SendRitual(SubRitualVictim, w => w.Write(pid));
                GraveyardWorld.MarkVictim(pid);
                bool freeplay = AmongUsClient.Instance != null && AmongUsClient.Instance.NetworkMode == NetworkModes.FreePlay;
                if (freeplay) p.MurderPlayer(p, MurderResultFlags.Succeeded);
                else Helpers.MurderPlayer(p, p, false);
                HalloweenPlugin.Logger.LogInfo($"{LogPrefix} pentagram: the demon took {p.Data.PlayerName}");
            }
            catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} demon kill failed: {e.Message}"); }
        }
    }

    // ------------------------------------------------------------------ Netz

    private static void SendRitual(byte sub, Action<MessageWriter> body)
    {
        try
        {
            if (PlayerControl.LocalPlayer == null || AmongUsClient.Instance == null) return;
            var w = UCRpc.Begin(HollowmereIntro.RpcModule);
            w.Write(sub);
            body?.Invoke(w);
            AmongUsClient.Instance.FinishRpcImmediately(w);
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} ritual send failed: {e.Message}"); }
    }

    internal static void HandleRitualRpc(byte sub, MessageReader reader)
    {
        if (HandleSummonRpc(sub, reader)) return;                  // Sub 33-38
        if (HandleDixiRpc(sub, reader)) return;                    // Sub 40
        if (HandleCurioRpc(sub, reader)) return;                   // Sub 41
        if (HandleMicRpc(sub, reader)) return;                     // Sub 42/43 (Funkmikrofon)
        if (HandleTapeRpc(sub, reader)) return;                    // Sub 44-46 (Tonband in der Kinderstube)
        var w = _current;
        if (sub == SubRitualCandle)
        {
            int idx = reader.ReadByte();
            if (w == null || idx >= 5) return;
            var sender = UCRpc.Sender;
            if (sender == null || sender.Data == null || sender.Data.IsDead) return;     // Geister zuenden nichts an
            if (!KillGate.Near(sender, w._ritualCandlePos[idx], RitualCandleReach)) return;   // D11: nicht aus der Ferne
            if (w.SummonRunning) return;
            w.SetRitualLit(idx, true);
            if (AmHost) w.SummonCandleLit(idx, sender.PlayerId);
            w.HostCheckRitual();
        }
        else if (sub == SubRitualStart)
        {
            if (w == null || !UCRpc.RequireHost("Hollowmere.Ritual")) return;
            for (int k = 0; k < 5; k++) w.SetRitualLit(k, true);
            w.StartRitual();
        }
        else if (sub == SubRitualVictim)
        {
            byte pid = reader.ReadByte();
            if (!UCRpc.RequireHost("Hollowmere.RitualVictim")) return;
            GraveyardWorld.MarkVictim(pid);
        }
    }

    private void RitualError(Exception e)
    {
        if (_ritualErrorLogged) return;
        _ritualErrorLogged = true;
        HalloweenPlugin.Logger.LogError($"{LogPrefix} pentagram failed (logged once): {e}");
    }

    // ------------------------------------------------------------------ Bodenbild

    /// <summary>Gezeichneter Kreis aus dem Paket (576x480, 160 Pixel je Meter, Mitte = Kreismitte); null, solange er fehlt, dann malt die Mod ihn selbst.</summary>
    private static Sprite CircleArt(string file) => HwArt.Get("villa_extra", file, 576f / RitualPpm, new Vector2(0.5f, 0.5f), null);

    /// <summary>Pentagramm in getrocknetem Blut: zwei Ringe um die Spitzen, der Stern (Spitze k zu k+2), leicht ausgefranst.</summary>
    private static Sprite PaintPentagram()
    {
        float rx = StarRx * 1.16f, ry = StarRy * 1.16f;                    // Aussenring
        int w = Mathf.CeilToInt((rx + 0.12f) * 2f * RitualPpm), h = Mathf.CeilToInt((ry + 0.12f) * 2f * RitualPpm);
        float cx = w / 2f, cy = h / 2f;
        var tips = new Vector2[5];
        for (int k = 0; k < 5; k++)
        {
            float a = Mathf.PI / 2f + k * 2f * Mathf.PI / 5f;
            tips[k] = new Vector2(cx + StarRx * RitualPpm * Mathf.Cos(a), cy + StarRy * RitualPpm * Mathf.Sin(a));
        }
        float line = 0.045f * RitualPpm;                                    // halbe Strichbreite in Pixeln
        var ink = new Color32(110, 14, 18, 0);
        return GraveyardWorld.Painted(w, h, new Vector2(0.5f, 0.5f), (x, y) =>
        {
            var p = new Vector2(x + 0.5f, y + 0.5f);
            float d = float.MaxValue;
            for (int k = 0; k < 5; k++) d = Mathf.Min(d, SegDist(p, tips[k], tips[(k + 2) % 5]));
            float ex = (p.x - cx) / RitualPpm, ey = (p.y - cy) / RitualPpm;
            float e1 = Mathf.Sqrt(ex * ex / (rx * rx) + ey * ey / (ry * ry));
            float e2 = Mathf.Sqrt(ex * ex / (StarRx * StarRx * 1.03f) + ey * ey / (StarRy * StarRy * 1.03f));
            float ringScale = Mathf.Min(rx, ry) * RitualPpm;
            d = Mathf.Min(d, Mathf.Abs(e1 - 1f) * ringScale);
            d = Mathf.Min(d, Mathf.Abs(e2 - 1f) * ringScale * 0.9f + 0.6f);
            float a = Mathf.Clamp01(line + 1f - d);
            if (a <= 0f) return new Color32(0, 0, 0, 0);
            float n = Mathf.PerlinNoise(x * 0.09f, y * 0.09f);                // getrocknet, nicht ueberall gleich deckend
            return new Color32(ink.r, ink.g, ink.b, (byte)(a * (150f + 90f * n)));
        });
    }

    private static float SegDist(Vector2 p, Vector2 a, Vector2 b)
    {
        var ab = b - a;
        float t = Mathf.Clamp01(Vector2.Dot(p - a, ab) / Mathf.Max(1e-4f, ab.sqrMagnitude));
        return Vector2.Distance(p, a + ab * t);
    }
}
