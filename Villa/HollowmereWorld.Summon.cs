// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
//
// HollowmereWorld.Summon - die Beschwoerung am Pentagramm des Seance Parlour (Feedback eines Mitspielers 28.10., n40-n43; Regeln vom User).
//
// - Kerzen: oben = 1, dann im Uhrzeigersinn 2-5 (Sternspitzen k: 1 -> 0, 2 -> 2, 3 -> 4, 4 -> 1, 5 -> 3). Wer sie anzuendet, ist egal;
//   der Host merkt sich die Reihenfolge. Wer die fuenfte anzuendet, beschwoert.
// - Option 1954 "Summoning Circle": Easy (Standard) = 4-1-3-5-2 ruft einen Guten (Tyrael, Castiel oder Bobby, gewuerfelt), jede
//   andere Folge einen Daemon (Diablo, Baal oder Mephisto). Hard = jedes Wesen hat seine Folge (Buchseiten), Castiel und Bobby
//   stehen in einem zweiten, versteckten Buch im Arbeitszimmer; jede andere Folge = ein gewuerfelter Daemon. Off = wie frueher:
//   brennen alle fuenf, steht der alte Daemon im Kreis (HollowmereWorld.Ritual.cs).
// - Buch: Lesetisch der Long Library ("READ"). Hoechstens die Haelfte der Spieler darf es lesen (Host vergibt, "geheime Aufgabe"
//   als Textzeile in der Aufgabenliste). Wer beschwoert, ohne gelesen zu haben, ruft einen Geist. Option 1957
//   "Summoning Without Reading": Instant Kill (Standard, Leiche in zwei Haelften) oder No Kill (harmloser Auftritt).
// - Wirkung (Host): Daemonen geben den Impostorn eine Ruestung bis zum naechsten Meeting und toeten 2-3 Spieler, die ihnen zu nahe
//   kommen (Diablo/Baal mit Feuer: verkohlte Leiche; Mephisto mit Gift: Tod nach 6 s oder beim Meeting, gruene Leiche).
//   Tyrael: Ruestung fuer Crew und Neutrale bis zum naechsten Meeting. Castiel: Gnade (Schutz vor dem Rauswurf im naechsten
//   Meeting) fuer Crew und Neutrale; Auftritt mit flackerndem Licht, Funken und Fluegelschatten. Bobby: die Weeping Angels schlafen
//   bis zum naechsten Meeting. Die Wesen bleiben 25 s, der Geist 4 s.
// - Klaenge: Resources/hw2026/villa_summon/summon_<wesen>.wav (tools/gen_summon_audio.py, eigene TTS-Zeilen und Stinger);
//   BepInEx/config/UnknownsHalloween/sounds/summon_<wesen>.wav|.ogg ersetzt sie, wenn der Spieler dort selbst etwas ablegt.
// RPC Modul 236: Sub 33 Wesen [wesen][beschwoerer] (Host), 34 Opfer [spieler][art] (Host, vor dem Kill), 35 Segen [art][n][ids]
// (Host), 36 Ruestung gebrochen [spieler] (jeder), 37 Lesen [buch] (jeder -> Host), 38 Lesen-Antwort [spieler][ok][buch] (Host).

using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using HarmonyLib;
using Hazel;
using TheOtherRoles;
using TMPro;
using UnityEngine;
using UnknownsAtlas;
using UnknownsCollection;
using Object = UnityEngine.Object;
using Being = UnknownsHalloween.SummonBeing;

namespace UnknownsHalloween;

using UnknownsHalloween.Fast; // Time, Mathf, Vector2 ... of UnityMath.cs / UnityFast.cs win over UnityEngine

internal sealed partial class HollowmereWorld
{
    public static CustomOption Summoning, UnreadSummonOutcome;
    private static bool UnreadSummonKills => UnreadSummonOutcome == null || UnreadSummonOutcome.getSelection() == 0;
    private const byte SubSummon = 33, SubSummonVictim = 34, SubBlessing = 35, SubArmorBroken = 36, SubRead = 37, SubReadResult = 38;

    private static readonly string[] BeingKey = { "diablo", "baal", "mephisto", "tyrael", "castiel", "bobby", "ghost", "cthulhu", "shadow_pact" };
    private static readonly string[] BeingName = { "Diablo", "Baal", "Mephisto", "Tyrael", "Castiel", "Bobby", "a restless ghost", "Cthulhu", "the Shadow Pact" };
    private static readonly Color[] BeingGlow =
    {
        new(1f, 0.35f, 0.15f), new(0.7f, 0.35f, 1f), new(0.45f, 1f, 0.35f), new(1f, 0.9f, 0.5f), new(0.75f, 0.85f, 1f), new(0.55f, 0.85f, 1f), new(0.8f, 0.9f, 1f),
        new(0.25f, 0.95f, 0.8f), new(0.55f, 0.3f, 0.9f),
    };
    // Kerzennummer (1 oben, im Uhrzeigersinn) -> Sternspitze k in HollowmereWorld.Ritual.cs
    private static readonly int[] NumberToTip = { -1, 0, 2, 4, 1, 3 };
    private static readonly int[] EasyGood = HollowmereSummonRules.EasyGood;
    private static readonly IReadOnlyDictionary<Being, int[]> HardCodes = HollowmereSummonRules.HardCodes;
    private const float SummonSecs = 25f, GhostSecs = 4f, DemonReach = 1.7f, PoisonDelay = 6f, ReadReach = 1.0f;

    // Buecher (Weltmeter): Lesetisch der Long Library, Regal im Arbeitszimmer (nur Hard)
    private static readonly UnityEngine.Vector2 BookMain = new(5.5f - 17f, 14f - 17.25f);      // read by name (DuoTest)
    private static readonly Vector2 BookAt = BookMain;
    private static readonly Vector2 BookHidden = new(32.3f - 17f, 14f - 19.15f);

    private static int SummonMode { get { try { return Summoning == null ? 0 : Summoning.getSelection(); } catch { return 0; } } }   // 0 Easy, 1 Hard, 2 Off

    // Host: Reihenfolge der Kerzen (Nummern 1-5) und wer zuletzt angezuendet hat
    private readonly List<int> _litOrder = new();
    private byte _lastLighter = 255;
    // Per world on every client: player ids must not carry blessings into another map or lobby.
    private readonly HashSet<byte> Readers = new(), ArmorBlessed = new(), Graced = new();
    private readonly HashSet<byte> PactProtected = new(), PactClaimed = new();
    private readonly Dictionary<byte, (int Kind, float At, float Hit, float Smoke)> _pendingBodies = new();
    private readonly Dictionary<byte, Sprite> _splitTop = new();
    private readonly Dictionary<byte, Material> _splitMat = new();
    private readonly List<(byte Pid, float At)> _poisoned = new();
    private Being _being;
    private byte _summoner = 255;
    private float _summonAt = -1f, _nextDemonKill;
    private int _demonKillsLeft;
    private SpriteRenderer _beingSr, _beingGlow, _wingShadow;
    private readonly List<(SpriteRenderer Sr, float Born, Vector2 V)> _fx = new();
    private bool _secretTaskAdded, _graceArmed;
    private static Sprite _sparkSprite, _puffSprite, _wingSprite;
    private static readonly Dictionary<string, Sprite> BeingSprites = new();
    private static readonly Dictionary<string, AudioClip> SummonClips = new();

    private const string SummonRes = "UnknownsHalloween.Resources.hw2026.villa_summon.";

    // ------------------------------------------------------------------ Zuruecksetzen (RitualBuild ruft es)

    private void SummonReset()
    {
        _litOrder.Clear();
        _lastLighter = 255;
        ClearSummonPlayers();
        _pendingBodies.Clear(); _splitTop.Clear(); _splitMat.Clear(); _poisoned.Clear();
        _summonAt = -1f; _summoner = 255;
        FigureFree();
        _jetSr = null;
        _beingSr = _beingGlow = _wingShadow = null;
        _fx.Clear();
        _secretTaskAdded = false;
        _graceArmed = false;
        CloseBook();
        DixiReset();                                                       // HollowmereWorld.Dixi.cs
        MicReset();                                                        // HollowmereWorld.RadioMic.cs
        if (_toastRoot != null) { Object.Destroy(_toastRoot); _toastRoot = null; }
    }

    private void ClearSummonPlayers()
    {
        Readers.Clear(); ArmorBlessed.Clear(); Graced.Clear();
        PactProtected.Clear(); PactClaimed.Clear();
        _graceArmed = _summonMeeting = false;
    }

    // ------------------------------------------------------------------ Kerzen (aus Ritual.cs)

    /// <summary>Host: eine Kerze wurde angezuendet (eigene oder per RPC). Liefert true, wenn die Beschwoerung uebernimmt.</summary>
    private bool SummonCandleLit(int tip, byte lighter)
    {
        if (SummonMode == 2) return false;
        int number = Array.IndexOf(NumberToTip, tip);
        if (number > 0 && !_litOrder.Contains(number)) _litOrder.Add(number);
        _lastLighter = lighter;
        return true;
    }

    /// <summary>Host: alle fuenf brennen -> welches Wesen?</summary>
    private Being PickBeing()
    {
        var lighter = PlayerControl.AllPlayerControls.ToArray().FirstOrDefault(p => p != null && p.PlayerId == _lastLighter);
        return HollowmereSummonRules.Pick(SummonMode, _litOrder.ToArray(), _lastLighter != 255 && Readers.Contains(_lastLighter),
            lighter != null && lighter.Data != null && IsImpostor(lighter), new System.Random());
    }

    private void HostStartSummon()
    {
        var being = PickBeing();
        byte summoner = _lastLighter;
        SendRitual(SubSummon, w => { w.Write((byte)being); w.Write(summoner); });
        StartSummon(being, summoner);
        HostSummonEffects(being, summoner);
    }

    // ------------------------------------------------------------------ Auftritt (alle Clients)

    private void StartSummon(Being being, byte summoner)
    {
        if (_ritualRoot == null) return;
        _being = being;
        _summoner = summoner;
        _summonAt = Time.time;
        _nextDemonKill = Time.time + 1.2f;
        _demonKillsLeft = HollowmereSummonRules.IsDemon(being) ? 2 + new System.Random().Next(0, 2) : 0;
        int layer = _root.gameObject.layer;
        if (_beingGlow == null)
        {
            var g = new GameObject("SummonGlow") { layer = layer };
            g.transform.SetParent(_ritualRoot, false);
            g.transform.localPosition = new Vector3(RitualAt.x, RitualAt.y, GraveyardWorld.AtlasMuseumBuilderFloorZ - 1.5f);
            g.transform.localScale = new Vector3(RitualScale, RitualScale, 1f);
            _beingGlow = g.AddComponent<SpriteRenderer>();
            _beingGlow.sprite = GraveyardWorld._floorGlowSprite;
        }
        if (_beingSr == null)
        {
            var d = new GameObject("SummonBeing") { layer = layer };
            d.transform.SetParent(_ritualRoot, false);
            var feet = RitualAt + new Vector2(0f, -0.2f);
            d.transform.localPosition = new Vector3(feet.x, feet.y, GraveyardWorld.Depth(feet.y));
            _beingSr = d.AddComponent<SpriteRenderer>();
        }
        _beingSr.sprite = BeingSprite(being);
        _beingSr.color = being == Being.Ghost ? new Color(0.8f, 0.9f, 1f, 0.75f) : Color.white;
        var glow = BeingGlow[(int)being];
        _beingGlow.color = new Color(glow.r, glow.g, glow.b, 0f);      // blendet erst ab dem naechsten Bild auf, sonst blitzt der Kreis einmal voll auf
        FigureStart(being);
        _beingSr.gameObject.SetActive(true);
        _beingGlow.gameObject.SetActive(true);
        if (being == Being.Bobby) AngelsAsleep = true;                 // jeder Client, bis zum Meeting (Angel.cs)
        if (being == Being.Castiel) CastielEntrance();
        PlaySummonSound(being == Being.ShadowPact ? "ghost" : BeingKey[(int)being]);
        if (PlayerControl.LocalPlayer != null && PlayerControl.LocalPlayer.PlayerId == summoner && being != Being.Ghost)
            Toast($"You summoned {BeingName[(int)being]}.");
        HalloweenPlugin.Logger.LogInfo($"{LogPrefix} summoning: {BeingName[(int)being]}");
    }

    private void SummonTick()
    {
        float now = Time.time;
        BodyTick(now);
        FxTick(now);
        ToastTick();
        BookTick();
        SecretTaskTick();
        if (ArmorBlessed.Count > 0) HwKillCheckGuard.Watch("the armour");
        if (_poisoned.Count > 0 && AmHost)
        {
            bool meeting = MeetingHud.Instance.Alive();
            for (int i = _poisoned.Count - 1; i >= 0; i--)
                if (meeting || now >= _poisoned[i].At) { var pid = _poisoned[i].Pid; _poisoned.RemoveAt(i); HostKill(pid, 1, false); }
        }
        if (_summonAt < 0f) return;
        float t = now - _summonAt;
        float dur = _being == Being.Ghost ? GhostSecs : SummonSecs;
        // Aufstieg 1 s (von unten aufgerichtet), sanftes Schweben, am Ende 1 s Absinken
        float rise = Mathf.Clamp01(t / 1f), sink = Mathf.Clamp01((t - dur) / 1f);
        if (_fig != null) FigureTick(now, t, dur);
        else if (_beingSr.Alive())
        {
            float k = rise * (1f - sink);
            _beingSr.SetScale(new Vector3(1f, Mathf.Max(0.01f, k), 1f));
            float bob = _being == Being.Mephisto || _being == Being.Ghost || _being == Being.Bobby ? 0.08f * Mathf.Sin(t * 2.2f) : 0f;
            var feet = RitualAt + new Vector2(0f, -0.2f + bob);
            _beingSr.SetLocalPos(new Vector3(feet.x, feet.y, GraveyardWorld.Depth(RitualAt.y - 0.2f)));
        }
        if (_beingGlow.Alive())
        {
            var c = BeingGlow[(int)_being];
            _beingGlow.SetTint(new Color(c.r, c.g, c.b, (0.7f + 0.3f * Mathf.Sin(t * 6f)) * rise * (1f - sink)));
        }
        if (_being == Being.Castiel && _wingShadow.Alive())
            _wingShadow.SetTint(new Color(0f, 0f, 0f, 0.55f * Mathf.Clamp01(t / 0.6f) * Mathf.Clamp01((2.6f - t) / 0.8f)));
        if (_fig == null && _being <= Being.Mephisto && (_being == Being.Diablo || _being == Being.Baal) && now >= _nextFireFx)
        {
            _nextFireFx = now + 0.12f;
            Spawn(_puffSprite ??= PaintPuff(), RitualAt + new Vector2(UnityEngine.Random.Range(-0.6f, 0.6f), UnityEngine.Random.Range(-0.3f, 0.2f)),
                new Vector2(0f, 0.9f), new Color(1f, 0.45f, 0.1f, 0.8f));
        }
        if (_being == Being.Cthulhu && now >= _nextFireFx)
        {
            if (_fig == null)
            {
                _nextFireFx = now + 0.4f;
                CthulhuFire(RitualAt + new Vector2(UnityEngine.Random.Range(-0.6f, 0.6f), UnityEngine.Random.Range(-0.2f, 0.2f)));
            }
            else if (t < dur)                                          // die Blitze schlagen links und rechts von ihm in den Ring, nicht vor seinem Gesicht
            {
                _nextFireFx = now + UnityEngine.Random.Range(0.5f, 0.9f);
                float w = UnityEngine.Random.Range(-0.6f, 0.45f);
                CthulhuFire(RitualAt + new Vector2((UnityEngine.Random.value < 0.5f ? -1f : 1f) * StarRx * 1.12f * Mathf.Cos(w), StarRy * 1.12f * Mathf.Sin(w) + 0.35f));
            }
        }
        if (AmHost && _demonKillsLeft > 0 && t > 1f && t < dur && now >= _nextDemonKill)
        {
            _nextDemonKill = now + 0.25f;
            HostDemonKill();
        }
        if (t > dur + 1f) EndSummon();
    }

    private float _nextFireFx;

    private void EndSummon()
    {
        _summonAt = -1f;
        FigureFree();
        if (_beingSr != null) _beingSr.gameObject.SetActive(false);
        if (_beingGlow != null) _beingGlow.gameObject.SetActive(false);
        if (_wingShadow != null) _wingShadow.gameObject.SetActive(false);
        for (int k = 0; k < 5; k++) SetRitualLit(k, false);
        _litOrder.Clear();
        AtlasMaps.Sfx("whoosh", 0.4f);
    }

    private bool SummonRunning => _summonAt >= 0f;

    // ------------------------------------------------------------------ Wirkung (Host)

    private void HostSummonEffects(Being being, byte summoner)
    {
        var alive = PlayerControl.AllPlayerControls.ToArray().Where(p => p != null && p.Data != null && !p.Data.IsDead && !p.Data.Disconnected).ToList();
        switch (being)
        {
            case Being.Ghost:
                var victim = alive.FirstOrDefault(p => p.PlayerId == summoner);
                if (victim != null && UnreadSummonKills) HostKill(victim.PlayerId, 2, true);
                break;
            case Being.Tyrael:
                HostBless(0, alive.Where(p => !IsImpostor(p)));
                break;
            case Being.Castiel:
                HostBless(1, alive.Where(p => !IsImpostor(p)));
                break;
            case Being.Bobby:
                break;                                                     // jeder Client: AngelsAsleep
            case Being.ShadowPact:
                var caller = alive.FirstOrDefault(p => p.PlayerId == summoner && IsImpostor(p));
                if (caller != null && PactClaimed.Add(summoner)) HostBless(2, new[] { caller });
                else if (caller != null)
                {
                    // Art 6 im Opfer-Kanal: aeltere Versionen kennen nur 0 bis 5 und tun nichts
                    SendRitual(SubSummonVictim, w => { w.Write(summoner); w.Write((byte)6); });
                    PactRefused(summoner);
                }
                break;
            default:
                HostBless(0, alive.Where(IsImpostor));
                break;
        }
    }

    /// <summary>Der Pakt war in dieser Partie schon beansprucht: das erfaehrt nur, wer beschworen hat.</summary>
    private void PactRefused(byte pid)
    {
        if (PlayerControl.LocalPlayer?.PlayerId == pid) Toast("The pact can only be claimed once per game.");
    }

    private void HostDemonKill()
    {
        foreach (var p in PlayerControl.AllPlayerControls.ToArray())
        {
            if (_demonKillsLeft <= 0) return;
            if (p == null || p.Data == null || p.Data.IsDead || p.Data.Disconnected || p.inVent) continue;
            if (DixiProtects(p)) continue;   // 05.11.: im Dixi versteckt
            if (Vector2.Distance(p.GetTruePosition(), RitualAt) > DemonReach) continue;
            if (_poisoned.Any(x => x.Pid == p.PlayerId)) continue;
            _demonKillsLeft--;
            if (PactProtected.Remove(p.PlayerId))
            {
                byte protectedPid = p.PlayerId;
                SendRitual(SubSummonVictim, w => { w.Write(protectedPid); w.Write((byte)5); });
                PactSpent(protectedPid);
                continue;
            }
            if (_being == Being.Mephisto)
            {
                _poisoned.Add((p.PlayerId, Time.time + PoisonDelay));
                byte pid = p.PlayerId;
                SendRitual(SubSummonVictim, w => { w.Write(pid); w.Write((byte)3); });   // 3 = vergiftet (nur Anzeige)
                MarkPoisoned(pid);
            }
            else HostKill(p.PlayerId, _being == Being.Cthulhu ? 4 : 0, true);
        }
    }

    /// <summary>Host: Vergiftete sterben, bevor das Meeting steht. So raeumt der Meeting-Start die Leiche mit ab und
    /// die Stimmkarte zeigt den Tod. Der Melder selbst bleibt aussen vor: ein toter Melder oeffnet kein Meeting,
    /// ihn holt weiter der Weg in SummonTick.</summary>
    private void HostPoisonBeforeMeeting(byte reporterId)
    {
        if (_poisoned.Count == 0 || !AmHost) return;
        for (int i = _poisoned.Count - 1; i >= 0; i--)
        {
            byte pid = _poisoned[i].Pid;
            if (pid == reporterId) continue;
            _poisoned.RemoveAt(i);
            HostKill(pid, 1, false);
        }
    }

    // StartMeeting statt ReportDeadBody (Review 20.11., B-2): ReportDeadBody kann nach dem Prefix noch ohne Meeting
    // zurueckkehren (Spiel vorbei, CheckTaskCompletion, Notfallknopf bei kritischer Sabotage), dann starben die
    // Vergifteten zu frueh. Der Host ruft StartMeeting erst nach allen Pruefungen auf (RpcStartMeeting ist im Spiel in
    // ReportDeadBody eingeinlined, ein Patch darauf griffe nie), und zwar vor dem Senden des Start-RPC: die Tode
    // erreichen die Clients also weiter vor dem Meeting.
    [HarmonyLib.HarmonyPatch(typeof(PlayerControl), nameof(PlayerControl.StartMeeting))]
    private static class PoisonBeforeMeetingPatch
    {
        [HarmonyLib.HarmonyPriority(HarmonyLib.Priority.Last)]
        public static void Prefix(PlayerControl __instance, bool __runOriginal)
        {
            if (!__runOriginal || __instance == null || MeetingHud.Instance != null) return;
            if (__instance.Data == null || __instance.Data.IsDead) return;
            try { _current?.HostPoisonBeforeMeeting(__instance.PlayerId); }
            catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} poison before meeting failed: {e.Message}"); }
        }
    }

    /// <summary>art: 0 Feuer, 1 Gift, 2 Geist (Leiche in zwei Haelften), 4 Blitzfeuer.</summary>
    private void HostKill(byte pid, int kind, bool announce)
    {
        var p = PlayerControl.AllPlayerControls.ToArray().FirstOrDefault(x => x != null && x.PlayerId == pid);
        if (p == null || p.Data == null || p.Data.IsDead) return;
        SendRitual(SubSummonVictim, w => { w.Write(pid); w.Write((byte)kind); });
        NoteVictim(pid, kind);
        MarkSummonVictim(pid, kind);
        try
        {
            bool freeplay = AmongUsClient.Instance != null && AmongUsClient.Instance.NetworkMode == NetworkModes.FreePlay;
            if (freeplay) p.MurderPlayer(p, MurderResultFlags.Succeeded);
            else Helpers.MurderPlayer(p, p, false);
            HalloweenPlugin.Logger.LogInfo($"{LogPrefix} summoning: {BeingName[(int)_being]} killed with {(kind == 0 ? "fire" : kind == 1 ? "poison" : kind == 4 ? "stormfire" : "ghost")}");
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} summon kill failed: {e.Message}"); }
    }

    private void HostBless(byte kind, IEnumerable<PlayerControl> who)
    {
        var ids = who.Select(p => p.PlayerId).ToList();
        SendRitual(SubBlessing, w => { w.Write(kind); w.Write((byte)ids.Count); foreach (var id in ids) w.Write(id); });
        ApplyBlessing(kind, ids);
    }

    private void ApplyBlessing(byte kind, List<byte> ids)
    {
        if (kind > 2) return;
        var set = kind == 0 ? ArmorBlessed : kind == 1 ? Graced : PactProtected;
        foreach (var id in ids) set.Add(id);
        if (kind == 0 && ids.Count > 0) HwKillCheckGuard.Ensure("the armour (blessing)", false);   // jeder Client: er kann der Moerder sein
        var lp = PlayerControl.LocalPlayer;
        if (lp != null && ids.Contains(lp.PlayerId))
        {
            BlessLights(kind);
            Toast(kind == 0 ? "A blessing armours you until the next meeting." : kind == 1 ? "Castiel's grace will shield you from the next vote." : "The Shadow Pact shields you from one demonic attack until the next meeting.");
        }
    }

    // ------------------------------------------------------------------ Meeting: Segen enden, Gnade wirkt (Host)

    private bool _summonMeeting;

    private void SummonMeetingTick()
    {
        bool meeting = MeetingHud.Instance.Alive() || ExileController.Instance.Alive();
        if (meeting && !_summonMeeting)
        {
            ArmorBlessed.Clear();                                          // Ruestung bis zum naechsten Meeting
            PactProtected.Clear();
            _graceArmed = Graced.Count > 0;
            if (SummonRunning) EndSummon();
            CloseBook();
        }
        if (!meeting && _summonMeeting && _graceArmed) { Graced.Clear(); _graceArmed = false; }   // Gnade: genau dieses Meeting
        _summonMeeting = meeting;
    }

    [HarmonyPatch(typeof(MeetingHud), nameof(MeetingHud.RpcVotingComplete))]
    private static class GracePatch
    {
        [HarmonyPriority(Priority.High)]
        private static void Prefix([HarmonyArgument(1)] ref NetworkedPlayerInfo exiled, [HarmonyArgument(2)] ref bool tie)
        {
            try
            {
                var world = _current;
                if (world == null || world._ritualRoot == null || exiled == null || !world.Graced.Contains(exiled.PlayerId) || exiled.IsDead) return;
                HalloweenPlugin.Logger.LogInfo($"{LogPrefix} summoning: Castiel's grace kept {exiled.PlayerName} in the game (host)");
                world.Graced.Remove(exiled.PlayerId);
                exiled = null;
                tie = false;
            }
            catch (Exception e) { HalloweenPlugin.Logger.LogError($"{LogPrefix} grace failed: {e.Message}"); }
        }
    }

    // ------------------------------------------------------------------ Ruestung (Tyrael fuer Crew und Neutrale, Daemonen fuer Impostor)
    //
    // Die Ruestung haelt den ersten Mordversuch auf, wie TORs Armored. Geprueft wird beim Moerder (TOR toetet lokal), darum
    // kennt jeder Client die Liste (Sub 35) und meldet den Bruch (Sub 36).
    //
    // 16.12.2026: In der Runde vom 13.12. hielt die Ruestung zwei Kills nicht auf. Sie hing nur an einem Postfix auf
    // Helpers.checkArmored. Gemessen im Selbsttest (zwei Laeufe, Freeplay, eine halbe Minute nach Kartenbau): der Postfix
    // laeuft in der frischen Runde nicht, weder aus TORs checkMuderAttempt heraus noch direkt gerufen; nach einigen tausend
    // Aufrufen lief er wieder. Umleitungen auf verwalteten TOR-Methoden sind unter Tiered Compilation nicht verlaesslich
    // (die Laufzeit wechselt die Code-Fassung, die Umleitung sitzt nur auf einer). Seitdem drei Stufen:
    //   1. Postfix auf Helpers.checkMuderAttempt (ArmorKillCheckPatch), bewacht von HwKillCheckGuard: beim Segen, alle 10 s
    //      solange jemand geruestet ist, und unmittelbar vor einem Klick auf den Kill-Knopf wird geprobt und bei Ausfall neu gesetzt.
    //   2. Der alte Postfix auf checkArmored bleibt (er deckt auch TORs Sonderfaelle, etwa den Fehlschuss des Sheriffs).
    //   3. Laesst sich die Umleitung nicht neu setzen, haelt der Kill-Knopf selbst (Il2Cpp-Methode, kein Tiering) den Kill auf.

    internal static int ArmorPatchSeen;          // Selbsttest: laeuft der Postfix auf checkArmored noch?
    private static bool _diagOldPathOnly;         // Selbsttest: Stufe 1 und 3 aus, zeigt den Fehler vom 13.12.

    /// <summary>Die Ruestung dieses Spielers bricht (beim Moerder): Liste, Meldung an alle, Schild-Effekt.</summary>
    private void BreakArmor(PlayerControl target, bool show)
    {
        byte pid = target.PlayerId;
        ArmorBlessed.Remove(pid);
        SendRitual(SubArmorBroken, w => w.Write(pid));
        if (show)
        {
            try { target.ShowFailedMurder(); } catch { }
            Toast("A blessing armoured your target. The armour is broken now.");
        }
        HalloweenPlugin.Logger.LogInfo($"{LogPrefix} summoning: the armour stopped a kill on {target.Data?.PlayerName}");
    }

    /// <summary>TORs Zusatzbedingung an der Ruestung: schiesst der Sheriff auf jemanden, den er nicht toeten darf, zaehlt das
    /// nicht als Mordversuch auf das Ziel (der Sheriff stirbt selbst), die Ruestung bleibt ganz.</summary>
    private static bool CountsAsAttempt(PlayerControl killer, PlayerControl target)
    {
        var sheriff = global::TheOtherRoles.TheOtherRoles.Sheriff.sheriff;
        if (sheriff == null || killer.PlayerId != sheriff.PlayerId) return true;
        return (Helpers.isEvil(target) && global::TheOtherRoles.TheOtherRoles.Sheriff.canKillNeutrals) || Helpers.isKiller(target);
    }

    [HarmonyPatch(typeof(Helpers), nameof(Helpers.checkMuderAttempt))]
    private static class ArmorKillCheckPatch
    {
        // Low: Verstecke und Schilde, die den Kill ohnehin verhindern, kommen zuerst; die Ruestung bricht nur, wenn sie gebraucht wird.
        [HarmonyPriority(Priority.Low)]
        private static void Postfix([HarmonyArgument(0)] PlayerControl killer, [HarmonyArgument(1)] PlayerControl target, ref MurderAttemptResult __result)
        {
            try
            {
                var world = _current;
                if (world == null || world._ritualRoot == null || world.ArmorBlessed.Count == 0 || _diagOldPathOnly) return;
                if (__result != MurderAttemptResult.PerformKill && __result != MurderAttemptResult.DelayVampireKill) return;
                if (killer == null || target == null || killer.PlayerId == target.PlayerId) return;      // Bomber-Probe, Selbsttod
                if (!world.ArmorBlessed.Contains(target.PlayerId) || !CountsAsAttempt(killer, target)) return;
                world.BreakArmor(target, killer == PlayerControl.LocalPlayer);
                __result = MurderAttemptResult.BlankKill;                                               // Abklingzeit laeuft neu, wie bei TORs Armored
            }
            catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} armour check failed: {e}"); }
        }
    }

    /// <summary>Alter Weg wie TORs Armored (Helpers.checkArmored laeuft beim Moerder; die Mehrfach-Ruestung von Forgotten Fixes
    /// haengt sich genauso an). Nicht verlaesslich, siehe oben.</summary>
    [HarmonyPatch(typeof(Helpers), nameof(Helpers.checkArmored))]
    private static class ArmorPatch
    {
        private static void Postfix(PlayerControl target, bool breakShield, bool showShield, bool additionalCondition, ref bool __result)
        {
            ArmorPatchSeen++;
            try
            {
                var world = _current;
                if (world == null || world._ritualRoot == null || __result || target == null || !additionalCondition || !world.ArmorBlessed.Contains(target.PlayerId)) return;
                if (breakShield)
                {
                    byte pid = target.PlayerId;
                    world.ArmorBlessed.Remove(pid);
                    SendRitual(SubArmorBroken, w => w.Write(pid));
                    HalloweenPlugin.Logger.LogInfo($"{LogPrefix} summoning: the armour stopped a kill on {target.Data?.PlayerName} (armour check)");
                }
                if (showShield) target.ShowFailedMurder();
                __result = true;
            }
            catch { }
        }
    }

    // Unmittelbar vor dem Kill ueber den Impostor-Knopf: die Umleitung proben und bei Ausfall neu setzen, dann laeuft TORs
    // eigener Prefix durch den frischen Wrapper. Nur wenn das Neusetzen scheitert, haelt der Knopf den Kill selbst auf.
    [HarmonyPatch(typeof(KillButton), nameof(KillButton.DoClick))]
    private static class ArmorButtonPatch
    {
        [HarmonyPriority(Priority.First)]
        private static void Prefix(KillButton __instance)
        {
            try
            {
                var world = _current;
                if (world == null || world._ritualRoot == null || world.ArmorBlessed.Count == 0 || __instance == null || _diagOldPathOnly) return;
                var lp = PlayerControl.LocalPlayer;
                var target = __instance.currentTarget;
                if (lp == null || target == null || __instance.isCoolingDown || target.PlayerId == lp.PlayerId) return;
                // dieselben Bedingungen wie TORs eigener Prefix: sonst braeche die Ruestung bei einem Klick, den TOR ohnehin verwirft
                if (!__instance.isActiveAndEnabled || !lp.CanMove || lp.Data == null || lp.Data.IsDead) return;
                if (!world.ArmorBlessed.Contains(target.PlayerId)) return;
                HwKillCheckGuard.Ensure("the armour (kill button)", false);
                if (HwKillCheckGuard.Alive() != false) return;                                           // Stufe 1 uebernimmt
                if (global::TheOtherRoles.TheOtherRoles.Deputy.handcuffedPlayers.Contains(lp.PlayerId)) return;
                HalloweenPlugin.Logger.LogWarning($"{LogPrefix} armour: the kill check could not be set again, the kill button holds the kill");
                world.BreakArmor(target, true);
                __instance.currentTarget = null;
                lp.SetKillTimer(GameOptionsManager.Instance.currentNormalGameOptions.KillCooldown);
            }
            catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} armour button check failed: {e}"); }
        }
    }

    // ------------------------------------------------------------------ Leichen: verkohlt, vergiftet, zerteilt

    private void NoteVictim(byte pid, int kind)
    {
        float now = Time.time;
        var (hit, smoke) = kind != 1 ? FigureStrike(pid) : (now, now);  // Gift: das Wesen schlug schon beim Vergiften zu
        _pendingBodies[pid] = (kind, now, hit, smoke);
        if (kind == 2) CaptureTopHalf(pid);
        if (kind == 4 && _jetStrip == null)                             // mit Bildfolge kommt der Blitz aus seiner Hand (<wesen>_jet)
        {
            var p = PlayerControl.AllPlayerControls.ToArray().FirstOrDefault(x => x != null && x.PlayerId == pid);
            if (p != null) CthulhuFire(p.GetTruePosition());
        }
    }

    // Kill-Szenen der Wesen (Blender, 26.11.): Dateien hk_summon_<wesen>_<ebene>_NN.png, Bildzahl, Blitze und Takt in
    // HalloweenCostumes.Standalone. Fehlen sie (aelteres Asset-Paket), sieht das Opfer wie bisher die Pentagramm-Szene.
    /// <summary>art wie HostKill: 0 Feuer (Diablo oder Baal), 1 Gift, 2 Geist, 4 Blitzfeuer.</summary>
    private static string SummonSceneKey(int kind, Being being) =>
        kind == 1 ? "mephisto" : kind == 2 ? "ghost" : kind == 4 ? "cthulhu" : being == Being.Baal ? "baal" : "diablo";

    /// <summary>Alle Clients: Opfer merken (kein Vanilla-Overlay, Todesursache). Auf dem Client des Opfers die Szene des
    /// Wesens, sonst die alte Pentagramm-Szene.</summary>
    private void MarkSummonVictim(byte pid, int kind)
    {
        try
        {
            var lp = PlayerControl.LocalPlayer;
            if (lp != null && lp.PlayerId == pid)
            {
                int color = lp.Data != null ? lp.Data.DefaultOutfit.ColorId : 0;
                if (HalloweenCostumes.PlayNamedScene("summon_" + SummonSceneKey(kind, _being), color))
                {
                    GraveyardWorld.DemonVictims.Add(pid);
                    return;
                }
            }
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} summon scene failed: {e.Message}"); }
        GraveyardWorld.MarkVictim(pid);
    }

    private void MarkPoisoned(byte pid)
    {
        var p = PlayerControl.AllPlayerControls.ToArray().FirstOrDefault(x => x != null && x.PlayerId == pid);
        if (p == null) return;
        FigureStrike(pid);
        try { foreach (var sr in p.GetComponentsInChildren<SpriteRenderer>()) if (sr != null && sr.gameObject.activeInHierarchy) sr.color = Color.Lerp(sr.color, new Color(0.6f, 1f, 0.5f), 0.35f); } catch { }
        if (PlayerControl.LocalPlayer != null && PlayerControl.LocalPlayer.PlayerId == pid) Toast("Mephisto's poison burns in your veins...");
    }

    private void CaptureTopHalf(byte pid)
    {
        try
        {
            var p = PlayerControl.AllPlayerControls.ToArray().FirstOrDefault(x => x != null && x.PlayerId == pid);
            var body = p?.cosmetics?.currentBodySprite?.BodySprite;
            if (body == null || body.sprite == null) return;
            var s = body.sprite;
            var r = s.textureRect;
            var top = Sprite.Create(s.texture, new Rect(r.x, r.y + r.height * 0.45f, r.width, r.height * 0.55f), new Vector2(0.5f, 0.1f), s.pixelsPerUnit);
            top.hideFlags |= HideFlags.HideAndDontSave;
            _splitTop[pid] = top;
            _splitMat[pid] = new Material(body.material);
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} top half failed: {e.Message}"); }
    }

    private void BodyTick(float now)
    {
        if (_pendingBodies.Count == 0) return;
        bool due = false;
        foreach (var e in _pendingBodies.Values) if (now >= e.Hit) { due = true; break; }
        if (!due) return;                                             // der Strahl ist noch unterwegs
        DeadBody[] bodies;
        try { bodies = Object.FindObjectsOfType<DeadBody>(); } catch { return; }
        foreach (var pid in _pendingBodies.Keys.ToList())
        {
            var (kind, at, hit, smoke) = _pendingBodies[pid];
            if (now < hit) continue;
            var b = bodies.FirstOrDefault(x => x.Alive() && x.ParentId == pid);
            if (!b.Alive()) { if (now - at > 6f) _pendingBodies.Remove(pid); continue; }
            _pendingBodies.Remove(pid);
            try
            {
                if (kind == 0 || kind == 4)
                {
                    foreach (var sr in b.GetComponentsInChildren<SpriteRenderer>()) if (sr.Alive()) sr.SetTint(new Color(0.2f, 0.16f, 0.14f, sr.Tint().a));
                    for (int i = 0; i < 10; i++)
                        Spawn(_puffSprite ??= PaintPuff(), (Vector2)b.Pos() + new Vector2(UnityEngine.Random.Range(-0.3f, 0.3f), 0.1f),
                            new Vector2(UnityEngine.Random.Range(-0.1f, 0.1f), 0.5f), new Color(0.25f, 0.25f, 0.25f, 0.7f), Mathf.Max(0f, smoke - now) + i * 0.35f, 2.5f);
                }
                else if (kind == 1)
                {
                    foreach (var sr in b.GetComponentsInChildren<SpriteRenderer>()) if (sr.Alive()) sr.SetTint(new Color(0.55f, 0.9f, 0.45f, sr.Tint().a));
                }
                else if (kind == 2 && _splitTop.TryGetValue(pid, out var top))
                {
                    var go = new GameObject("SplitTop") { layer = b.gameObject.layer };
                    go.transform.SetParent(b.transform, false);
                    go.SetLocalPos(new Vector3(0.62f, 0.05f, -0.0005f));
                    go.SetLocalRot(Quaternion.Euler(new Vector3(0f, 0f, -78f)));
                    var sr = go.AddComponent<SpriteRenderer>();
                    sr.SetSprite(top);
                    if (_splitMat.TryGetValue(pid, out var m) && m.Alive()) sr.material = m;
                    var p = Engine.Everyone.FirstOrDefault(x => x.Alive() && x.PlayerId == pid);
                    if (p.Alive() && p.Info().Alive()) PlayerMaterial.SetColors(p.Info().DefaultOutfit.ColorId, sr);
                }
            }
            catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} body look failed: {e.Message}"); }
        }
    }

    // ------------------------------------------------------------------ Castiel: Licht flackert und platzt, Funken, Fluegelschatten

    private void CastielEntrance()
    {
        _flickerUntil = Time.time + 2.6f;                                  // Sicht flackert, Scheinwerfer gehen aus (Uhr-Mechanik)
        foreach (var pv in _candles)
        {
            if (Vector2.Distance(pv.Pos, RitualAt) > 9f) continue;
            for (int i = 0; i < 12; i++)
                Spawn(_sparkSprite ??= PaintSpark(), pv.Pos + new Vector2(0f, 1.2f),
                    new Vector2(UnityEngine.Random.Range(-1.6f, 1.6f), UnityEngine.Random.Range(-0.4f, 1.8f)), new Color(1f, 0.9f, 0.55f), 0.55f + i * 0.02f, 0.8f, true);
        }
        if (_wingShadow == null && _ritualRoot != null)
        {
            var go = new GameObject("CastielWings") { layer = _root.gameObject.layer };
            go.transform.SetParent(_ritualRoot, false);
            // an der Nordwand hinter dem Kreis (Kamin), ueber allem im Raum
            go.transform.localPosition = new Vector3(RitualAt.x, RitualAt.y + 2.7f, GraveyardWorld.Depth(RitualAt.y - 3f));
            _wingShadow = go.AddComponent<SpriteRenderer>();
            _wingShadow.sprite = _wingSprite ??= PaintWings();
        }
        if (_wingShadow != null) { _wingShadow.gameObject.SetActive(true); _wingShadow.color = new Color(0f, 0f, 0f, 0f); }
    }

    // ------------------------------------------------------------------ Teilchen

    private void Spawn(Sprite s, Vector2 at, Vector2 v, Color c, float delay = 0f, float life = 1.2f, bool gravity = false)
    {
        if (_ritualRoot == null || s == null) return;
        var go = new GameObject("SummonFx") { layer = _root.gameObject.layer };
        go.transform.SetParent(_ritualRoot, false);
        go.transform.localPosition = new Vector3(at.x, at.y, GraveyardWorld.Depth(at.y - 2f));
        var sr = go.AddComponent<SpriteRenderer>();
        sr.sprite = s; sr.color = new Color(c.r, c.g, c.b, 0f);
        _fx.Add((sr, Time.time + delay, gravity ? new Vector2(v.x, v.y) : v));
        _fxLife[sr.GetInstanceID()] = (life, c, gravity);
    }

    private readonly Dictionary<int, (float Life, Color C, bool Gravity)> _fxLife = new();

    private void FxTick(float now)
    {
        for (int i = _fx.Count - 1; i >= 0; i--)
        {
            var (sr, born, v) = _fx[i];
            if (!sr.Alive()) { _fx.RemoveAt(i); continue; }
            var (life, c, grav) = _fxLife.TryGetValue(sr.GetInstanceID(), out var l) ? l : (1.2f, Color.white, false);
            float t = now - born;
            if (t < 0f) continue;
            if (t > life) { _fxLife.Remove(sr.GetInstanceID()); Object.Destroy(sr.gameObject); _fx.RemoveAt(i); continue; }
            var vv = grav ? new Vector2(v.x, v.y - 4f * t) : v;
            sr.SetLocalPos(sr.LocalPos() + ((Vector3)(vv * Time.deltaTime)));
            float a = Mathf.Clamp01(t / 0.1f) * Mathf.Clamp01((life - t) / (life * 0.6f));
            sr.SetTint(new Color(c.r, c.g, c.b, c.a * a));
            float sc = grav ? 1f : 1f + t * 0.8f;
            sr.SetScale(new Vector3(sc, sc, 1f));
        }
    }

    private static Sprite PaintPuff() => GraveyardWorld.Painted(48, 48, new Vector2(0.5f, 0.5f), (x, y) =>
    {
        float d = Vector2.Distance(new Vector2(x, y), new Vector2(24, 24)) / 24f;
        return new Color32(255, 255, 255, (byte)(255 * Mathf.Clamp01(1f - d) * Mathf.Clamp01(1f - d)));
    });

    private static Sprite PaintSpark() => GraveyardWorld.Painted(12, 12, new Vector2(0.5f, 0.5f), (x, y) =>
    {
        float d = Vector2.Distance(new Vector2(x, y), new Vector2(6, 6)) / 6f;
        return new Color32(255, 255, 255, (byte)(255 * Mathf.Clamp01(1.2f - d)));
    });

    /// <summary>Zwei grosse Fluegel als Schatten (Silhouette aus Federreihen), 4,2 x 2,2 m.</summary>
    private static Sprite PaintWings() => GraveyardWorld.Painted(672, 352, new Vector2(0.5f, 0.2f), (x, y) =>
    {
        float u = (x - 336f) / 336f, v = y / 352f;                   // u -1..1, v 0..1
        float au = Mathf.Abs(u);
        if (au < 0.08f) return new Color32(0, 0, 0, 0);
        // Fluegelkontur: oben bogenfoermig, unten Federspitzen
        float topEdge = 0.35f + 0.6f * Mathf.Sin(Mathf.Clamp01((au - 0.08f) / 0.92f) * Mathf.PI * 0.85f) * (1f - au * 0.35f);
        float feathers = 0.12f + 0.25f * au + 0.06f * Mathf.Abs(Mathf.Sin(au * 26f));
        if (v > topEdge || v < feathers) return new Color32(0, 0, 0, 0);
        float soft = Mathf.Clamp01((topEdge - v) * 12f) * Mathf.Clamp01((v - feathers) * 12f);
        return new Color32(0, 0, 0, (byte)(255 * soft));
    });

    // ------------------------------------------------------------------ Bilder und Klaenge

    private static Sprite BeingSprite(Being b)
    {
        if (b == Being.ShadowPact) return null;                       // the pact uses the existing circle glow, no creature
        string key = BeingKey[(int)b];
        // 06.11. (Feedback eines Mitspielers: "ghost shouldnt be same model as bobby"): eigener Spukgeist summon_ghost.png (GPT); mit einem
        // aelteren Asset-Paket ohne das Bild bleibt es beim blassen Bobby-Umriss von vorher
        if (b == Being.Ghost && !HalloweenAssets.Exists(SummonRes + "summon_ghost.png")) key = "bobby";
        if (BeingSprites.TryGetValue(key, out var s) && s != null) return s;
        var res = SummonRes + $"summon_{key}.png";
        if (!HalloweenAssets.Exists(res)) return null;
        var tex = new Texture2D(2, 2, TextureFormat.RGBA32, false);
        if (!ImageConversion.LoadImage(tex, HalloweenAssets.Read(res), false)) return null;
        tex.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
        s = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(0.5f, 0.03f), tex.height / 2.6f);
        s.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
        BeingSprites[key] = s;
        return s;
    }

    private static void PlaySummonSound(string key)
    {
        try
        {
            var clip = SummonClip(key);
            if (clip == null) return;
            float vol = 1f;
            var lp = PlayerControl.LocalPlayer;
            if (lp != null) vol = Mathf.Clamp01(1.15f - Vector2.Distance(lp.GetTruePosition(), RitualAt) / 18f);
            if (vol <= 0.05f) return;
            if (SoundManager.Instance != null) SoundManager.Instance.PlaySound(clip, false, vol);
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} summon sound failed: {e.Message}"); }
    }

    /// <summary>Eigene Datei des Spielers (config/UnknownsHalloween/sounds/summon_&lt;wesen&gt;.wav oder .ogg) vor dem eingebauten Klang.</summary>
    private static AudioClip SummonClip(string key)
    {
        if (SummonClips.TryGetValue(key, out var c) && c != null) return c;
        try
        {
            string dir = Path.Combine(BepInEx.Paths.ConfigPath, "UnknownsHalloween", "sounds");
            foreach (var ext in new[] { ".wav", ".ogg" })
            {
                string f = Path.Combine(dir, $"summon_{key}{ext}");
                if (!File.Exists(f)) continue;
                c = ext == ".wav" ? WavClip(File.ReadAllBytes(f), key) : OggClip(f, key);
                if (c != null) { HalloweenPlugin.Logger.LogInfo($"{LogPrefix} summon sound {key}: own file {f}"); break; }
            }
        }
        catch { }
        if (c == null)
        {
            var res = SummonRes + $"summon_{key}.wav";
            if (HalloweenAssets.Exists(res)) c = WavClip(HalloweenAssets.Read(res), key);
        }
        if (c != null) SummonClips[key] = c;
        return c;
    }

    private static AudioClip WavClip(byte[] d, string name)
    {
        if (d == null || d.Length < 44) return null;
        int ch = BitConverter.ToInt16(d, 22), rate = BitConverter.ToInt32(d, 24), bits = BitConverter.ToInt16(d, 34);
        int pos = 12;
        while (pos + 8 <= d.Length)
        {
            int len = BitConverter.ToInt32(d, pos + 4);
            if (d[pos] == 'd' && d[pos + 1] == 'a' && d[pos + 2] == 't' && d[pos + 3] == 'a') { pos += 8; break; }
            pos += 8 + len;
        }
        if (bits != 16 || pos >= d.Length) return null;
        int n = (d.Length - pos) / 2;
        var f = new float[n];
        for (int i = 0; i < n; i++) f[i] = BitConverter.ToInt16(d, pos + i * 2) / 32768f;
        var clip = AudioClip.Create("summon_" + name, n / ch, ch, rate, false);
        clip.SetData(f, 0);
        clip.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
        return clip;
    }

    /// <summary>Ogg ueber den NVorbis-Decoder, den Unknown's Collection mitbringt (per Reflection; fehlt er, bleibt es beim WAV).</summary>
    private static AudioClip OggClip(string file, string name)
    {
        using var stream = File.OpenRead(file);
        return HwOgg.Clip(HwOgg.Decode(stream), "summon_" + name);
    }

    // ------------------------------------------------------------------ Buch

    private void OfferBooks()
    {
        if (SummonMode == 2 || _bookRoot.Alive()) return;
        var lp = PlayerControl.LocalPlayer;
        if (!lp.Alive() || !lp.Info().Alive() || lp.Info().IsDead) return;
        if (AtlasMaps.CanReach(BookAt, ReadReach)) { AtlasMaps.OfferUse("READ", "task_villa_btn_secret.png", () => RequestRead(0)); return; }
        if (SummonMode == 1 && AtlasMaps.CanReach(BookHidden, ReadReach)) AtlasMaps.OfferUse("READ", "task_villa_btn_secret.png", () => RequestRead(1));
    }

    private void RequestRead(byte book)
    {
        var lp = PlayerControl.LocalPlayer;
        if (!lp.Alive()) return;
        if (AmHost) { HostRead(lp.PlayerId, book); return; }
        SendRitual(SubRead, w => w.Write(book));
    }

    private void HostRead(byte pid, byte book)
    {
        int players = PlayerControl.AllPlayerControls.ToArray().Count(p => p != null && p.Data != null && !p.Data.Disconnected);
        int cap = Math.Max(1, players / 2);
        bool ok = Readers.Contains(pid) || Readers.Count < cap;
        if (ok) Readers.Add(pid);
        SendRitual(SubReadResult, w => { w.Write(pid); w.Write(ok); w.Write(book); });
        ReadResult(pid, ok, book);
    }

    private void ReadResult(byte pid, bool ok, byte book)
    {
        if (ok) Readers.Add(pid);
        var lp = PlayerControl.LocalPlayer;
        if (lp == null || lp.PlayerId != pid) return;
        OpenBook(ok ? book : (byte)255);
    }

    private void SecretTaskTick()
    {
        var lp = PlayerControl.LocalPlayer;
        if (_secretTaskAdded || !lp.Alive() || !Readers.Contains(lp.PlayerId) || lp.myTasks == null) return;
        _secretTaskAdded = true;
        try
        {
            var task = new GameObject("HollowmereSecretTask").AddComponent<ImportantTextTask>();
            task.transform.SetParent(lp.transform, false);
            task.Text = "<color=#d4a017>Secret: light the five candles of the pentagram (Seance Parlour) in the right order</color>";
            lp.myTasks.Insert(0, task);
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} secret task failed: {e.Message}"); }
    }

    // ---- Buch-Oberflaeche: eigene Bildschirm-Canvas ueber dem HUD (HalloweenUI, wie die anderen Halloween-Menues; 28.10. abends:
    // die erste Fassung hing an der HUD-Ebene, lag unter den Knoepfen und die Abdunkelung war winzig). Zwei Seiten: links Bild
    // und Name, rechts die Folge und eine Notiz. Blaettern mit den Knoepfen oder Pfeiltasten, schliessen mit X, Esc oder Klick daneben.

    private GameObject _bookRoot;
    private int _bookPage;
    private byte _book;
    private bool _bookForImpostor;
    private readonly List<(string Title, Being[] Pics, string Line, string Note)> _pages = new();
    private UnityEngine.UI.Image[] _pagePics = Array.Empty<UnityEngine.UI.Image>();
    private TextMeshProUGUI[] _picNames = Array.Empty<TextMeshProUGUI>();
    private TextMeshProUGUI _tTitle, _tLine, _tNote, _tNav;
    private GameObject _bPrev, _bNext;
    private static Sprite _bookSprite, _candleSprite;
    private int _candlePage = -1;
    private TextMeshProUGUI[] _candleNums = Array.Empty<TextMeshProUGUI>();

    private void OpenBook(byte book)
    {
        CloseBook();
        if (!HudManager.InstanceExists) return;
        _book = book;
        _bookForImpostor = PlayerControl.LocalPlayer != null && IsImpostor(PlayerControl.LocalPlayer);
        _pages.Clear();
        string unreadWarning = UnreadSummonKills ? "It will tear them apart." : "It appears without harming them.";
        // 05.11. (Feedback 29.10.): vorne der Kerzenkreis mit den Nummern, die Warnung als eigene Seite mit dem Spukgeist
        _candlePage = book == 255 ? -1 : 0;
        if (book != 255)
            _pages.Add(("The Candle Circle", Array.Empty<Being>(), "Top = 1, then clockwise",
                "Five candles stand on the pentagram in the Seance Parlour. Count from the top candle clockwise. Only the right order calls a guardian; any other wakes a demon."));
        if (book == 255)
            _pages.Add(("The pages are blank", Array.Empty<Being>(), "", "The ink fades before your eyes. Too many have read this book already."));
        else if (SummonMode == 0)
        {
            _pages.Add(("The Guardians", new[] { Being.Tyrael, Being.Castiel, Being.Bobby }, "4 - 1 - 3 - 5 - 2", "Light the candles in this order and one of them will answer."));
            _pages.Add(("The Demons", new[] { Being.Diablo, Being.Baal, Being.Mephisto }, "any other order", "Diablo and Baal burn whoever comes close, Mephisto poisons them."));
            _pages.Add(("Cthulhu", new[] { Being.Cthulhu }, "An uncertain call", "A failed ritual can also call Cthulhu. His stormfire flashes like lightning and leaves its victims charred."));
            _pages.Add(("The Restless Ghost", new[] { Being.Ghost }, "Read before you call", "Whoever lights the last candle without having read this book calls a restless ghost. " + unreadWarning));
        }
        else
        {
            var list = book == 0 ? new[] { Being.Diablo, Being.Baal, Being.Mephisto, Being.Cthulhu, Being.Tyrael } : new[] { Being.Castiel, Being.Bobby };
            string[] notes =
            {
                "Lord of Terror. Burns whoever comes too close and armours the traitors.",
                "Lord of Destruction. Burns whoever comes too close and armours the traitors.",
                "Lord of Hatred. Poisons whoever comes too close and armours the traitors.",
                "The Archangel of Justice. Armours the innocent until the next meeting.",
                "An angel of the Lord. His grace shields the innocent from the next vote.",
                "An old hunter's ghost. He keeps the stone angels asleep until the next meeting.",
                "",
                "An ancient horror. Stormfire strikes like lightning, chars nearby victims, and armours the traitors.",
            };
            foreach (var b in list) _pages.Add((BeingName[(int)b], new[] { b }, string.Join(" - ", HardCodes[b]), notes[(int)b]));
            _pages.Add(("The Restless Ghost", new[] { Being.Ghost }, "Any other order wakes a demon", "Whoever lights the last candle without having read a book calls a restless ghost. " + unreadWarning));
        }

        if (HollowmereSummonRules.ShowPactPage(_bookForImpostor, book != 255))
            _pages.Add(("The Shadow Pact", Array.Empty<Being>(), string.Join(" - ", HollowmereSummonRules.PactCode),
                "Traitors only. Once per game: absorb one demonic attack before the next meeting. No killer is summoned. Reading is still required. "
                + (UnreadSummonKills ? "The restless ghost ignores this ward." : "An unread summoning calls a harmless ghost.")));

        const float W = 1500f, H = 860f;
        _bookRoot = HalloweenUI.Canvas("HollowmereBook", 9400, true);
        HalloweenUI.Backdrop(_bookRoot, CloseBook);
        var panel = HalloweenUI.CenterPanel(_bookRoot, new Vector2(W, H));
        // Pergament mit Falz in der Mitte
        var paper = new GameObject("Paper");
        paper.transform.SetParent(panel.transform, false);
        var prt = paper.AddComponent<RectTransform>();
        prt.anchorMin = Vector2.zero; prt.anchorMax = Vector2.one;
        prt.offsetMin = new Vector2(HalloweenUI.FrameW + 14f, HalloweenUI.FrameW + 90f);
        prt.offsetMax = new Vector2(-HalloweenUI.FrameW - 14f, -HalloweenUI.FrameW - 14f);
        var pimg = paper.AddComponent<UnityEngine.UI.Image>();
        pimg.sprite = _bookSprite ??= PaintBook();
        pimg.raycastTarget = false;

        // linke Seite: bis zu drei Bilder nebeneinander, Titel darueber
        _tTitle = HalloweenUI.Label(paper, "", 54f, new Color32(80, 34, 22, 255), new Vector2(0f, 1f), new Vector2(0.5f, 1f),
                                    new Vector2(0.5f, 1f), new Vector2(0f, -30f), new Vector2(-60f, 80f), TMPro.TextAlignmentOptions.Center);
        HalloweenUI.Heading(_tTitle);
        _pagePics = new UnityEngine.UI.Image[3];
        _picNames = new TextMeshProUGUI[3];
        // 06.11. (User: weisses Bild beim Neuoeffnen): die Kerzen-Nummern starben mit dem alten Buch; ShowCandleCircle griff
        // auf die zerstoerten Labels zu, warf, und ShowPage setzte danach kein Bild mehr (leeres Image = weisses Feld)
        _candleNums = Array.Empty<TextMeshProUGUI>();
        for (int i = 0; i < 3; i++)
        {
            var g = new GameObject($"Pic{i}");
            g.transform.SetParent(paper.transform, false);
            var rt = g.AddComponent<RectTransform>();
            rt.anchorMin = rt.anchorMax = new Vector2(0.25f, 0.45f);
            rt.pivot = new Vector2(0.5f, 0.5f);
            _pagePics[i] = g.AddComponent<UnityEngine.UI.Image>();
            _pagePics[i].preserveAspect = true;
            _pagePics[i].raycastTarget = false;
            // Name unter dem Bild (User 28.10.)
            _picNames[i] = HalloweenUI.Label(g, "", 30f, new Color32(80, 34, 22, 255), new Vector2(0f, 0f), new Vector2(1f, 0f),
                                             new Vector2(0.5f, 1f), new Vector2(0f, -4f), new Vector2(40f, 44f), TMPro.TextAlignmentOptions.Center);
            HalloweenUI.Heading(_picNames[i]);
        }
        // rechte Seite: Folge gross, Notiz darunter
        _tLine = HalloweenUI.Label(paper, "", 64f, new Color32(140, 18, 18, 255), new Vector2(0.5f, 0.5f), new Vector2(1f, 0.5f),
                                   new Vector2(0.5f, 0.5f), new Vector2(0f, 110f), new Vector2(-80f, 120f), TMPro.TextAlignmentOptions.Center);
        HalloweenUI.Heading(_tLine);
        _tNote = HalloweenUI.Label(paper, "", 34f, new Color32(60, 45, 35, 255), new Vector2(0.5f, 0.5f), new Vector2(1f, 0.5f),
                                   new Vector2(0.5f, 0.5f), new Vector2(0f, -90f), new Vector2(-110f, 260f), TMPro.TextAlignmentOptions.Center);
        // unten: blaettern, Seitenzahl, schliessen
        float by = HalloweenUI.FrameW + 18f;
        _bPrev = HalloweenUI.Button(panel, "<", new Vector2(-170f, by), new Vector2(110f, 56f), HalloweenUI.Grey, () => Flip(-1));
        _bNext = HalloweenUI.Button(panel, ">", new Vector2(170f, by), new Vector2(110f, 56f), HalloweenUI.Grey, () => Flip(1));
        _tNav = HalloweenUI.Label(panel, "", 30f, HalloweenUI.Muted, new Vector2(0.5f, 0f), new Vector2(0.5f, 0f), new Vector2(0.5f, 0f),
                                  new Vector2(0f, by + 8f), new Vector2(200f, 44f), TMPro.TextAlignmentOptions.Center);
        HalloweenUI.CloseButton(panel, "", CloseBook);
        _bookPage = 0;
        ShowPage();
        try { PlayerControl.LocalPlayer.moveable = false; } catch { }
        AtlasMaps.Sfx("whoosh", 0.35f);
    }

    private void ShowPage()
    {
        var p = _pages[_bookPage];
        HalloweenUI.SetText(_tTitle, p.Title);
        HalloweenUI.SetText(_tLine, p.Line);
        HalloweenUI.SetText(_tNote, p.Note);
        HalloweenUI.SetText(_tNav, _pages.Count > 1 ? $"{_bookPage + 1} / {_pages.Count}" : "");
        if (_bPrev != null) _bPrev.SetActive(_bookPage > 0);
        if (_bNext != null) _bNext.SetActive(_bookPage < _pages.Count - 1);
        int n = p.Pics.Length;
        ShowCandleCircle(_bookPage == _candlePage);
        for (int i = 0; i < _pagePics.Length; i++)
        {
            var img = _pagePics[i];
            if (i == 0 && _bookPage == _candlePage) continue;
            if (i >= n) { img.enabled = false; HalloweenUI.SetText(_picNames[i], ""); continue; }
            img.enabled = true;
            img.sprite = BeingSprite(p.Pics[i]);
            HalloweenUI.SetText(_picNames[i], BeingName[(int)p.Pics[i]]);
            var rt = img.rectTransform;
            float h = n == 1 ? 520f : 380f, w = n == 1 ? 500f : 220f;
            rt.sizeDelta = new Vector2(w, h);
            rt.anchoredPosition = new Vector2(n == 1 ? 0f : (i - 1) * 225f, n == 1 ? -10f : 0f);
        }
    }

    /// <summary>Kerzenkreis-Seite: der Stern mit fuenf Kerzen im ersten Bildplatz, die Nummern als Text darueber (oben = 1, dann im
    /// Uhrzeigersinn, wie im Seance Parlour). Ein geliefertes Bild villa_extra/book_candles.png ersetzt die Zeichnung, die Nummern bleiben.</summary>
    private void ShowCandleCircle(bool on)
    {
        if (_pagePics.Length == 0) return;
        var img = _pagePics[0];
        if (_candleNums.Length == 0)
        {
            _candleNums = new TextMeshProUGUI[5];
            for (int k = 0; k < 5; k++)
            {
                _candleNums[k] = HalloweenUI.Label(img.gameObject, (k + 1).ToString(), 46f, new Color32(140, 18, 18, 255), new Vector2(0.5f, 0.5f),
                                                   new Vector2(0.5f, 0.5f), new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(60f, 60f),
                                                   TMPro.TextAlignmentOptions.Center);
                HalloweenUI.Heading(_candleNums[k]);
            }
        }
        foreach (var t in _candleNums) t.gameObject.SetActive(on);
        if (!on) return;
        if (_candleSprite == null)
        {
            var tex = HwArt.LoadTexture("villa_extra", "book_candles.png");
            _candleSprite = tex != null
                ? Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(0.5f, 0.5f), 100f)
                : PaintCandleCircle();
            _candleSprite.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
        }
        img.enabled = true;
        img.sprite = _candleSprite;
        HalloweenUI.SetText(_picNames[0], "");
        const float size = 500f;
        img.rectTransform.sizeDelta = new Vector2(size, size);
        img.rectTransform.anchoredPosition = new Vector2(0f, 10f);
        for (int k = 0; k < 5; k++)
        {
            float a = (90f - 72f * k) * Mathf.Deg2Rad;                     // 1 oben, dann im Uhrzeigersinn
            _candleNums[k].rectTransform.anchoredPosition = new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (size * 0.5f * 1.14f);   // ausserhalb der Kerzen
        }
    }

    /// <summary>Gezeichneter Kerzenkreis (520 x 520): Ring und Pentagramm in getrocknetem Blut, an jeder Spitze eine Kerze.</summary>
    private static Sprite PaintCandleCircle()
    {
        const int S = 520;
        var c = new Vector2(S / 2f, S / 2f);
        var tips = new Vector2[5];
        for (int k = 0; k < 5; k++) { float a = (90f - 72f * k) * Mathf.Deg2Rad; tips[k] = c + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * 178f; }
        return GraveyardWorld.Painted(S, S, new Vector2(0.5f, 0.5f), (x, y) =>
        {
            var p = new Vector2(x, y);
            var blood = new Color32(128, 20, 18, 255);
            // Kerzen: Wachs, Docht, Flamme
            foreach (var t in tips)
            {
                var d = p - t;
                if (Mathf.Abs(d.x) <= 11f && d.y >= -26f && d.y <= 6f) return new Color32(236, 226, 196, 255);
                if (Mathf.Abs(d.x) <= 1.5f && d.y > 6f && d.y <= 11f) return new Color32(40, 30, 25, 255);
                float fx = d.x / 7f, fy = (d.y - 20f) / 11f;
                if (fx * fx + fy * fy <= 1f) return fy > 0.2f ? new Color32(255, 214, 90, 255) : new Color32(255, 150, 40, 255);
            }
            float r = Vector2.Distance(p, c);
            if (Mathf.Abs(r - 205f) <= 4f || Mathf.Abs(r - 190f) <= 2f) return blood;
            for (int k = 0; k < 5; k++)
            {
                var a = tips[k]; var b = tips[(k + 2) % 5];
                var ab = b - a;
                float u = Mathf.Clamp01(Vector2.Dot(p - a, ab) / ab.sqrMagnitude);
                if (Vector2.Distance(p, a + ab * u) <= 3.5f) return blood;
            }
            return new Color32(0, 0, 0, 0);
        });
    }

    private void BookTick()
    {
        if (!_bookRoot.Alive()) { OfferBooks(); return; }
        bool dead = PlayerControl.LocalPlayer?.Data?.IsDead ?? true;
        if (Input.GetKeyDown(KeyCode.Escape) || dead) { CloseBook(); return; }
        if (_bookForImpostor != IsImpostor(PlayerControl.LocalPlayer)) { CloseBook(); return; }
        if (Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D)) Flip(1);
        if (Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A)) Flip(-1);
    }

    private void Flip(int d)
    {
        if (!_bookRoot.Alive()) return;
        int n = Mathf.Clamp(_bookPage + d, 0, _pages.Count - 1);
        if (n == _bookPage) return;
        _bookPage = n;
        ShowPage();
        AtlasMaps.Sfx("click", 0.4f);
    }

    private void CloseBook()
    {
        if (!_bookRoot.Alive()) return;
        Object.Destroy(_bookRoot);
        _bookRoot = null;
        try { if (PlayerControl.LocalPlayer.Alive()) PlayerControl.LocalPlayer.moveable = true; } catch { }
    }

    /// <summary>Aufgeschlagenes Buch als Bild: zwei Pergamentseiten mit Falz und gealterten Raendern (900 x 520).</summary>
    private static Sprite PaintBook()
    {
        const int W = 900, H = 520;
        var tex = new Texture2D(W, H, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
        var px = new Color32[W * H];
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++)
            {
                float fold = Mathf.Abs(x - W / 2f);
                float n = Mathf.PerlinNoise(x * 0.02f, y * 0.02f);
                float shade = Mathf.Clamp01(fold / 60f) * 0.25f + 0.75f;
                float edge = Mathf.Min(Mathf.Min(x, W - 1 - x), Mathf.Min(y, H - 1 - y));
                float age = Mathf.Clamp01(1f - edge / 40f) * 0.25f;
                px[y * W + x] = new Color32((byte)((236 - 30 * n) * shade * (1f - age)), (byte)((222 - 34 * n) * shade * (1f - age * 1.2f)),
                                            (byte)((180 - 40 * n) * shade * (1f - age * 1.5f)), 255);
            }
        tex.SetPixels32(px);
        tex.Apply(false, false);
        tex.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
        var s = Sprite.Create(tex, new Rect(0, 0, W, H), new Vector2(0.5f, 0.5f), 100f);
        s.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
        return s;
    }

    // ------------------------------------------------------------------ Autotest (UC_HALLOWEEN_DIAG=villalarge,summon)

    private void DiagSummon(PlayerControl lp)
    {
        int[] order = EasyGood;
        switch (_diagStep)
        {
            case 0:
                try { lp.NetTransform.RpcSnapTo(BookAt); } catch { }
                _diagStep = 1; _diagAt = Time.time + 1f; return;
            case 1:
                RequestRead(0);
                _diagStep = 2; _diagAt = Time.time + 1.2f; return;
            case 2:
                AtlasMaps.Shot("summon", "book1");
                _diagStep = 3; _diagAt = Time.time + 0.6f; return;
            case 3:
                Flip(1);
                _diagStep = 4; _diagAt = Time.time + 0.8f; return;
            case 4:
                AtlasMaps.Shot("summon", "book2");
                _diagStep = 5; _diagAt = Time.time + 0.6f; return;
            case 5:
                CloseBook();
                try { lp.NetTransform.RpcSnapTo(RitualAt + new Vector2(0f, -2.4f)); } catch { }
                _diagStep = 6; _diagAt = Time.time + 1f; return;
            default:
            {
                int k = _diagStep - 6;
                if (k < order.Length)
                {
                    LightRitualLocal(NumberToTip[order[k]]);
                    _diagStep++; _diagAt = Time.time + 0.5f; return;
                }
                if (k == order.Length) { _diagStep++; _diagAt = Time.time + 2.5f; return; }
                if (k == order.Length + 1)
                {
                    AtlasMaps.Shot("summon", "being_" + BeingKey[(int)_being]);
                    HalloweenPlugin.Logger.LogInfo($"{LogPrefix} diag summon: {BeingName[(int)_being]}, armour {ArmorBlessed.Count}, grace {Graced.Count}, readers {Readers.Count}");
                    _diagStep++; _diagAt = Time.time + 4f; return;
                }
                AtlasMaps.Shot("summon", "later");
                _diagTask++; _diagStep = 0; _diagAt = Time.time + 1f; return;
            }
        }
    }

    // Autotest (UC_HALLOWEEN_DIAG=villalarge,armor): die Ruestung gegen einen Mordversuch, frisch und nachdem beide TOR-Methoden
    // heiss gelaufen sind (so faellt die Umleitung in einer echten Sitzung aus). Zuletzt der alte Weg allein, als Beleg.
    private PlayerControl _diagArmorTarget;
    private float _diagHotUntil;
    private int _diagHotCalls;

    private void DiagArmor(PlayerControl lp)
    {
        void Info(string t) => HalloweenPlugin.Logger.LogInfo($"{LogPrefix} diag armor: {t}");
        void Fail(string t) => HalloweenPlugin.Logger.LogError($"{LogPrefix} diag: FAIL armor: {t}");
        MurderAttemptResult Attempt(string label, bool want)
        {
            int seenA = ArmorPatchSeen, seenK = HwKillCheckCanary.Seen;
            var r = Helpers.checkMuderAttempt(lp, _diagArmorTarget);
            bool left = ArmorBlessed.Contains(_diagArmorTarget.PlayerId);
            Info($"{label}: result {r} (want {(want ? "BlankKill" : "any")}), armour left {left} (want {(want ? "False" : "any")}), " +
                 $"postfix runs: checkArmored +{ArmorPatchSeen - seenA}, checkMuderAttempt +{HwKillCheckCanary.Seen - seenK}");
            if (want && (r != MurderAttemptResult.BlankKill || left)) Fail($"{label}: the armour did not stop the attempt ({r})");
            return r;
        }
        // der alte Postfix, direkt von hier gerufen (ein anderer Aufrufweg als der aus TORs checkMuderAttempt heraus)
        bool Direct()
        {
            int seen = ArmorPatchSeen;
            try { Helpers.checkArmored(null, false, false); } catch { }
            return ArmorPatchSeen != seen;
        }
        switch (_diagStep)
        {
            case 0:
                _diagArmorTarget = PlayerControl.AllPlayerControls.ToArray().FirstOrDefault(p => p != null && p != lp && p.Data != null && !p.Data.IsDead && !IsImpostor(p));
                if (_diagArmorTarget == null) { Fail("no living crew dummy"); _diagTask++; _diagStep = 0; return; }
                Info($"target {_diagArmorTarget.Data.PlayerName}, kill check alive {HwKillCheckGuard.Alive()}, heals so far {HwKillCheckGuard.Heals}");
                ApplyBlessing(0, new List<byte> { _diagArmorTarget.PlayerId });
                _diagStep = 1; _diagAt = Time.time + 0.3f; return;
            case 1:
                Attempt("1 fresh", true);
                Info($"1 right after: postfix on checkArmored called directly: alive {Direct()}");
                _diagHotUntil = Time.time + 6f; _diagHotCalls = 0;
                _diagStep = 2; return;
            case 2:
                // beide Methoden heiss laufen lassen (je Frame 20 Aufrufe ohne Wirkung), danach uebersetzt die Laufzeit sie neu
                for (int i = 0; i < 20; i++)
                {
                    try { Helpers.checkArmored(null, false, false); } catch { }
                    try { Helpers.checkMuderAttempt(null, lp); } catch { }
                    _diagHotCalls++;
                }
                if (Time.time < _diagHotUntil) return;
                _diagStep = 3; _diagAt = Time.time + 3f; return;
            case 3:
            {
                int seenA = ArmorPatchSeen;
                try { Helpers.checkArmored(null, false, false); } catch { }
                Info($"2 after {_diagHotCalls} calls each: postfix on checkArmored alive {ArmorPatchSeen != seenA}, kill check alive {HwKillCheckGuard.Alive()}");
                _diagOldPathOnly = true;
                ArmorBlessed.Add(_diagArmorTarget.PlayerId);
                var old = Attempt("3 old path alone (the state of 13.12.)", false);
                Info(old == MurderAttemptResult.BlankKill ? "3 old path still works in this run" : "3 old path alone lets the kill through: this is the bug of 13.12.");
                _diagOldPathOnly = false;
                ArmorBlessed.Clear();
                ApplyBlessing(0, new List<byte> { _diagArmorTarget.PlayerId });      // wie im Spiel: der Segen probt die Umleitung
                _diagStep = 4; _diagAt = Time.time + 0.3f; return;
            }
            case 4:
                Attempt("4 after the calls, new path", true);
                Info($"heals now {HwKillCheckGuard.Heals}, kill check alive {HwKillCheckGuard.Alive()}");
                AtlasMaps.Shot("armor", "after");
                _diagStep = 5; _diagAt = Time.time + 0.5f; return;
            default:
                ArmorBlessed.Clear();
                _diagTask++; _diagStep = 0; _diagAt = Time.time + 0.5f; return;
        }
    }

    // Hinweis-Banner oben in der Mitte (28.10. abends, User: "nicht als Leave/Error-Meldung"): eigene, nicht blockierende
    // Canvas, 4 s sichtbar, die letzte halbe Sekunde ausgeblendet
    private GameObject _toastRoot;
    private TextMeshProUGUI _toastText;
    private float _toastUntil = -1f;

    private void Toast(string text)
    {
        try
        {
            if (_toastRoot == null)
            {
                _toastRoot = HalloweenUI.Canvas("HollowmereToast", 8800, false);
                var box = HalloweenUI.Panel(_toastRoot, new Vector2(900f, 96f), new Vector2(0.5f, 1f), new Vector2(0.5f, 1f), new Vector2(0f, -120f));
                _toastText = HalloweenUI.Label(box, "", 32f, Color.white, Vector2.zero, Vector2.one, new Vector2(0.5f, 0.5f),
                                               Vector2.zero, new Vector2(-40f, -10f), TMPro.TextAlignmentOptions.Center);
            }
            HalloweenUI.SetText(_toastText, text);
            _toastRoot.SetActive(true);
            _toastUntil = Time.time + 4f;
        }
        catch { }
    }

    private void ToastTick()
    {
        if (!_toastRoot.Alive() || !_toastRoot.IsOn()) return;
        float left = _toastUntil - Time.time;
        if (left <= 0f || MeetingHud.Instance.Alive()) { _toastRoot.SetOn(false); return; }
        var cg = _toastRoot.GetComponent<CanvasGroup>() ?? _toastRoot.AddComponent<CanvasGroup>();
        cg.alpha = Mathf.Clamp01(left / 0.5f);
        cg.blocksRaycasts = false;
    }

    // ------------------------------------------------------------------ Netz (aus HandleRitualRpc)

    internal static bool HandleSummonRpc(byte sub, MessageReader reader)
    {
        var w = _current;
        switch (sub)
        {
            case SubSummon:
            {
                var being = (Being)reader.ReadByte();
                byte summoner = reader.ReadByte();
                if (w == null || !UCRpc.RequireHost("Hollowmere.Summon") || (int)being >= BeingKey.Length) return true;
                for (int k = 0; k < 5; k++) w.SetRitualLit(k, true);
                w.StartSummon(being, summoner);
                return true;
            }
            case SubSummonVictim:
            {
                byte pid = reader.ReadByte(); int kind = reader.ReadByte();
                if (w == null || !UCRpc.RequireHost("Hollowmere.SummonVictim")) return true;
                if (kind == 3) w.MarkPoisoned(pid);
                else if (kind == 5) w.PactSpent(pid);
                else if (kind == 6) w.PactRefused(pid);
                else if (kind <= 4) { w.NoteVictim(pid, kind); w.MarkSummonVictim(pid, kind); }
                return true;
            }
            case SubBlessing:
            {
                byte kind = reader.ReadByte(); int n = reader.ReadByte();
                var ids = new List<byte>();
                for (int i = 0; i < n; i++) ids.Add(reader.ReadByte());
                if (w == null || w._ritualRoot == null || !UCRpc.RequireHost("Hollowmere.Blessing")) return true;
                w.ApplyBlessing(kind, ids);
                return true;
            }
            case SubArmorBroken:
                byte armoredPid = reader.ReadByte();
                // D11: nur wer ueberhaupt toeten kann, bricht eine fremde Ruestung (der Host fuer die Wesen, sonst man selbst)
                var breaker = UCRpc.Sender;
                if (breaker == null || (breaker.PlayerId != armoredPid && !UnknownsNet.SenderIsHost(breaker) && !TrickOrTreat.MayKill(breaker)))
                {
                    HalloweenPlugin.Logger.LogWarning($"{LogPrefix} summoning: broken armour of {armoredPid} reported by {breaker?.Data?.PlayerName ?? "?"} ignored");
                    return true;
                }
                if (w != null && w.ArmorBlessed.Remove(armoredPid) && PlayerControl.LocalPlayer != null && PlayerControl.LocalPlayer.PlayerId == armoredPid)
                    w.Toast("Your armour stopped an attack. It is broken now.");
                return true;
            case SubRead:
            {
                byte book = reader.ReadByte();
                var sender = UCRpc.Sender;
                if (w == null || !AmHost || sender == null || sender.Data == null || sender.Data.IsDead) return true;
                // nur wer wirklich am Buch steht
                var spot = book == 0 ? BookAt : BookHidden;
                if (Vector2.Distance(sender.GetTruePosition(), spot) > ReadReach + 0.8f) return true;
                w.HostRead(sender.PlayerId, book);
                return true;
            }
            case SubReadResult:
            {
                byte pid = reader.ReadByte(); bool ok = reader.ReadBoolean(); byte book = reader.ReadByte();
                if (w == null || !UCRpc.RequireHost("Hollowmere.Read")) return true;
                w.ReadResult(pid, ok, book);
                return true;
            }
        }
        return false;
    }
}
