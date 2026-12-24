// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
//
// HollowmereWorld.AngelBody - bodies of Weeping Angel victims slip through time (option 2161, User 24.12.).
//
// 1) The body is there for 5 s, fades away, is gone for 5 s, comes back, and so on. While it is gone (or on its way) its
//    collider is off: nobody can report, clean or eat it. Every client counts from the moment its own body appeared, so
//    there is nothing to send; the difference between two players is their latency.
// 2) Reporting such a body first rewinds everybody, then the meeting starts. The host holds the report back in
//    ReportDeadBody, sends SubAngelRewind and repeats the report once the rewind is over.
//    The rewind is the Time Master's: same recorded positions (TOR keeps them for every player, with or without a Time
//    Master), same length (option "Rewind Time", played twice as fast), same blue screen. TOR's own flag
//    TimeMaster.isRewinding stays untouched, because Forgotten Fixes reads it as "the Time Master was saved by his shield"
//    and because TOR leaves the Time Master himself out, while here everybody goes back.

using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using TheOtherRoles;
using UnknownsCollection;
using UnityEngine;
using static TheOtherRoles.TheOtherRoles;

namespace UnknownsHalloween;

using UnknownsHalloween.Fast; // Time, Mathf, Vector2 ... of UnityMath.cs / UnityFast.cs win over UnityEngine

internal sealed partial class HollowmereWorld
{
    internal const byte SubAngelRewind = 16;     // -                      Host -> alle, vor dem Meeting

    private const float BodyThere = 5f, BodyGone = 5f, BodySlip = 0.5f;
    private const float RewindSlack = 0.35f;     // the host waits a little longer than the rewind takes (latency)

    private static bool AngelTimeOn { get { try { return AngelTimeBodies == null || AngelTimeBodies.getBool(); } catch { return true; } } }

    // ------------------------------------------------------------------ the body comes and goes

    private sealed class SlipBody
    {
        public DeadBody Body;
        public float Since;
        public readonly Dictionary<int, (SpriteRenderer Sr, UnityEngine.Color Color)> Srs = new();
        public readonly List<(Transform T, UnityEngine.Vector3 Scale)> Parts = new();
        public float Shown = 1f, NextLook;
        public SpriteRenderer Vortex;
    }

    private readonly List<SlipBody> _slipBodies = new();
    private float _nextSlipScan;

    /// <summary>1 = there, 0 = gone, between = on the way. Pure function of the body's age.</summary>
    internal static float SlipAt(float age)
    {
        float t = age % (BodyThere + BodySlip + BodyGone + BodySlip);
        if (t < BodyThere) return 1f;
        t -= BodyThere;
        if (t < BodySlip) return 1f - t / BodySlip;
        t -= BodySlip;
        if (t < BodyGone) return 0f;
        return (t - BodyGone) / BodySlip;
    }

    private void AngelBodyTick()
    {
        float now = Time.time;
        if (AngelVictims.Count > 0 && now >= _nextSlipScan)
        {
            _nextSlipScan = now + 0.2f;
            if (AngelTimeOn)
                foreach (var db in UnityEngine.Object.FindObjectsOfType<DeadBody>())
                {
                    if (!db.Alive() || !AngelVictims.Contains(db.ParentId) || _slipBodies.Exists(b => b.Body == db)) continue;
                    var sb = new SlipBody { Body = db, Since = now };
                    for (int c = 0; c < db.transform.childCount; c++) { var t = db.transform.GetChild(c); sb.Parts.Add((t, t.localScale)); }
                    SlipLook(sb);
                    _slipBodies.Add(sb);
                }
        }
        for (int i = _slipBodies.Count - 1; i >= 0; i--)
        {
            var b = _slipBodies[i];
            if (!b.Body.Alive()) { if (b.Vortex.Alive()) UnityEngine.Object.Destroy(b.Vortex.gameObject); _slipBodies.RemoveAt(i); continue; }
            // a body that is being reported stays as it is
            float there = _rewinding || b.Body.Reported ? 1f : SlipAt(now - b.Since);
            SlipShow(b, there, now);
            VortexShow(b, there, (now - b.Since) % (BodyThere + BodySlip + BodyGone + BodySlip) > BodyThere + BodySlip);
        }
    }

    /// <summary>Remember the look of every picture of the body, also of those other mods hang onto it later (snowman, costumes).</summary>
    private static void SlipLook(SlipBody b)
    {
        foreach (var sr in b.Body.GetComponentsInChildren<SpriteRenderer>(true))
        {
            if (!sr.Alive()) continue;
            int id = sr.GetInstanceID();
            if (!b.Srs.ContainsKey(id)) b.Srs[id] = (sr, sr.color);
        }
    }

    private static void SlipShow(SlipBody b, float there, float now)
    {
        if (there >= 1f && b.Shown >= 1f) return;
        bool look = b.Shown >= 1f || now >= b.NextLook;      // new pictures may turn up while the body is away
        if (there == b.Shown && !look) return;
        if (look) { b.NextLook = now + 0.1f; SlipLook(b); }
        b.Shown = there;
        // the vortex is open in the middle of the way: that is when the body goes through
        float k = Mathf.Clamp01((there - 0.2f) / 0.6f);
        k = k * k * (3f - 2f * k);
        // The body's own transform stays as it is: other mods work out sizes from it. Only its original pictures shrink.
        foreach (var (t, scale) in b.Parts) if (t.Alive()) t.localScale = scale * Mathf.Lerp(0.2f, 1f, k);
        foreach (var (sr, color) in b.Srs.Values)
        {
            if (!sr.Alive()) continue;
            var c = color;
            c.r *= Mathf.Lerp(0.45f, 1f, k); c.a *= k;       // towards the cold blue of the vortex
            sr.color = c;
        }
        try { if (b.Body.myCollider != null) b.Body.myCollider.enabled = there >= 1f; } catch { }
    }

    // The drawn vortex on the floor (Resources/villa/villa_angel_zeit_01..10.png): opens and closes once per way. Without the
    // files the body only fades.
    private const int VortexFrames = 10;
    private const float VortexWide = 1.25f;      // world units of the 256 px picture
    private readonly List<Sprite> _vortex = new();

    private void VortexLoad()
    {
        VortexFree();
        try
        {
            for (int i = 1; i <= VortexFrames; i++)
            {
                string res = $"UnknownsHalloween.Resources.villa_angel_zeit_{i:00}.png";
                var data = HalloweenAssets.Exists(res) ? HalloweenAssets.Read(res) : null;
                var tex = data == null ? null : new Texture2D(2, 2, TextureFormat.RGBA32, false);
                if (tex == null || !ImageConversion.LoadImage(tex, data, true)) { VortexFree(); return; }
                tex.wrapMode = TextureWrapMode.Clamp;
                tex.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
                var sp = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new UnityEngine.Vector2(0.5f, 0.5f), tex.width / VortexWide, 0, SpriteMeshType.FullRect);
                sp.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
                _vortex.Add(sp);
            }
            HalloweenPlugin.Logger.LogInfo($"{LogPrefix} body vortex: {_vortex.Count} pictures");
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} body vortex: {e.Message}"); VortexFree(); }
    }

    private void VortexFree()
    {
        foreach (var sp in _vortex) if (sp.Alive()) { var tex = sp.texture; UnityEngine.Object.Destroy(sp); if (tex.Alive()) UnityEngine.Object.Destroy(tex); }
        _vortex.Clear();
    }

    private void VortexShow(SlipBody b, float there, bool coming)
    {
        bool on = there > 0f && there < 1f && _vortex.Count == VortexFrames;
        if (!on) { if (b.Vortex.Alive() && b.Vortex.enabled) b.Vortex.enabled = false; return; }
        if (!b.Vortex.Alive())
        {
            var go = new GameObject("AngelBodyVortex") { layer = b.Body.gameObject.layer };
            go.transform.SetParent(_root, false);
            b.Vortex = go.AddComponent<SpriteRenderer>();
        }
        b.Vortex.enabled = true;
        int i = (int)((coming ? there : 1f - there) * VortexFrames);
        b.Vortex.sprite = _vortex[Math.Clamp(i, 0, VortexFrames - 1)];
        var at = b.Body.transform.position;
        b.Vortex.transform.position = new UnityEngine.Vector3(at.x - 0.1f, at.y - 0.12f, at.z + 0.0005f);      // on the floor, under the body (its picture lies a little left)
    }

    private void AngelBodyDestroy()
    {
        foreach (var b in _slipBodies) {
            if (b.Body.Alive()) SlipShow(b, 1f, Time.time);
            if (b.Vortex.Alive()) UnityEngine.Object.Destroy(b.Vortex.gameObject);
        }
        _slipBodies.Clear();
        VortexFree();
        RewindStop();
        _heldReporter = byte.MaxValue;
    }

    // ------------------------------------------------------------------ rewind

    private static bool _rewinding;
    private static System.Reflection.FieldInfo _positions;       // GameHistory is internal
    private static readonly List<(UnityEngine.Vector3 Pos, bool Free)> _rewindPath = new();
    private static int _rewindAt;
    private static float _rewindFrom, _rewindLen;

    private static float RewindSeconds => Mathf.Clamp(TimeMaster.rewindTime, 1f, 10f) / 2f;

    private static void RewindStart()
    {
        try
        {
            var lp = PlayerControl.LocalPlayer;
            if (_rewinding || !lp.Alive() || MeetingHud.Instance.Alive()) return;
            _rewindPath.Clear();
            _positions ??= AccessTools.Field(AccessTools.TypeByName("TheOtherRoles.GameHistory"), "localPlayerPositions");
            if (_positions?.GetValue(null) is List<Tuple<UnityEngine.Vector3, bool>> path)
                foreach (var t in path) _rewindPath.Add((t.Item1, t.Item2));
            _rewindAt = 0; _rewindFrom = Time.time; _rewindLen = RewindSeconds;
            _rewinding = true;
            if (MapBehaviour.Instance) MapBehaviour.Instance.Close();
            if (Minigame.Instance) Minigame.Instance.ForceClose();
            lp.moveable = false;
            if (lp.inVent && lp.Info().Alive() && !lp.Info().IsDead)
                foreach (var v in ShipStatus.Instance.AllVents)
                {
                    v.CanUse(lp.Info(), out bool can, out _);
                    if (!can) continue;
                    lp.MyPhysics.RpcExitVent(v.Id); v.SetButtons(false);
                    break;
                }
            var hud = HudManager.Instance;
            hud.FullScreen.color = new UnityEngine.Color(0f, 0.5f, 0.8f, 0.3f);
            hud.FullScreen.enabled = true;
            hud.FullScreen.gameObject.SetActive(true);
            HalloweenPlugin.Logger.LogInfo($"{LogPrefix} rewind before the report: {_rewindPath.Count} positions, {_rewindLen:F1} s");
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} rewind failed: {e.Message}"); RewindStop(); }
    }

    private static void RewindTick()
    {
        if (!_rewinding) return;
        var lp = PlayerControl.LocalPlayer;
        float p = (Time.time - _rewindFrom) / _rewindLen;
        if (!lp.Alive() || p >= 1f || MeetingHud.Instance.Alive()) { RewindStop(); return; }
        lp.moveable = false;
        // the newest position comes first; positions from ladders, vents and the like are only passed through (as TOR does)
        int to = Math.Min(_rewindPath.Count - 1, (int)(p * _rewindPath.Count));
        if (to < _rewindAt) return;
        _rewindAt = to;
        while (to > 0 && !_rewindPath[to].Free && _rewindPath.Exists(x => x.Free)) to--;
        if (to >= 0 && _rewindPath[to].Free) lp.transform.position = _rewindPath[to].Pos;
    }

    private static void RewindStop()
    {
        if (!_rewinding) return;
        _rewinding = false;
        _rewindPath.Clear();
        try { if (HudManager.Instance.Alive()) HudManager.Instance.FullScreen.enabled = false; } catch { }
        try { if (PlayerControl.LocalPlayer.Alive() && !MeetingHud.Instance.Alive()) PlayerControl.LocalPlayer.moveable = true; } catch { }
    }

    // ------------------------------------------------------------------ the held report (host)

    private static byte _heldReporter = byte.MaxValue, _heldBody;
    private static float _heldUntil;
    private static bool _heldPass;

    private static void HeldReportTick()
    {
        if (_heldReporter == byte.MaxValue || Time.time < _heldUntil) return;
        byte who = _heldReporter;
        _heldReporter = byte.MaxValue;
        if (!AmHost || MeetingHud.Instance.Alive()) return;
        // the reporter may have left or died on the way: the body was found all the same
        var p = Engine.Everyone.FirstOrDefault(x => x.Alive() && x.PlayerId == who && x.Info().Alive() && !x.Info().Disconnected) ?? PlayerControl.LocalPlayer;
        var body = GameData.Instance.GetPlayerById(_heldBody);
        if (!p.Alive() || body == null) return;
        _heldPass = true;
        try { p.ReportDeadBody(body); }
        finally { _heldPass = false; }
    }

    /// <summary>True = the report goes through now.</summary>
    private static bool ReportMayPass(PlayerControl reporter, NetworkedPlayerInfo target)
    {
        if (_heldPass || _current == null) return true;
        if (_heldReporter != byte.MaxValue) return false;                      // one report is on its way already
        if (target == null || reporter == null || !AngelTimeOn || !AngelVictims.Contains(target.PlayerId)) return true;
        if (MeetingHud.Instance.Alive() || ExileController.Instance.Alive()) return true;   // the original turns it down itself
        if (!AmHost) return false;                                             // TOR's unchecked report runs everywhere; only the host decides
        _heldReporter = reporter.PlayerId;
        _heldBody = target.PlayerId;
        _heldUntil = Time.time + RewindSeconds + RewindSlack;
        try
        {
            var w = UCRpc.Begin(HollowmereIntro.RpcModule);
            w.Write(SubAngelRewind);
            AmongUsClient.Instance.FinishRpcImmediately(w);
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} rewind send failed: {e.Message}"); }
        RewindStart();
        return false;
    }

    [HarmonyPatch(typeof(PlayerControl), nameof(PlayerControl.ReportDeadBody))]
    private static class AngelReportPatch
    {
        // After the locks (Priority.First): a report another mod turns down must not rewind anybody.
        [HarmonyPriority(Priority.Low)]
        public static bool Prefix(PlayerControl __instance, [HarmonyArgument(0)] NetworkedPlayerInfo target, bool __runOriginal)
        {
            if (!__runOriginal) return false;
            try { return ReportMayPass(__instance, target); }
            catch (Exception e)
            {
                HalloweenPlugin.Logger.LogWarning($"{LogPrefix} report of an angel victim: {e.Message}");
                _heldReporter = byte.MaxValue;
                return true;
            }
        }
    }

    [HarmonyPatch(typeof(RPCProcedure), nameof(RPCProcedure.resetVariables))]
    private static class AngelRewindResetPatch
    {
        public static void Postfix() { RewindStop(); _heldReporter = byte.MaxValue; }
    }
}
