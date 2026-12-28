// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
//
// HollowmereWorld.SummonAnim - die Wesen der Beschwoerung bewegen sich im Raum (User 23.12.2026). Reine Anzeige: Regeln, Reichweite,
// Zeiten und RPCs bleiben, wie sie in HollowmereWorld.Summon.cs stehen; jeder Client rechnet alles aus denselben Ereignissen.
//
// - Figur: Bildfolge Resources/hw2026/summon_fig/<wesen>_NN.png (Assets/SummonIngame, 15 Bilder je Sekunde), Angaben in <wesen>.txt:
//     Zeile 1  Bildzahl, Bildpunkte je Meter, Drehpunkt x y (0..1)
//     Zeile 2  letztes Bild (1-basiert) von Auftritt, Stand, Angriff, Abgang
//     Zeile 3  Maul bzw. Hand beim Angriff nach rechts, Meter ab Kreismitte (nur Wesen mit Strahl); dritte Zahl, falls da:
//              Angriffsbild, bei dem der Strahl losbricht (sonst 3,5)
//   Dazu je nach Wesen <wesen>_jet (Strahl vom Maul zum Opfer) und <wesen>_hit (bricht am Opfer selbst aus dem Boden).
//   Geladen wird erst beim Auftritt, hoechstens ein Bild je Frame und immer vor der Wiedergabe her; am Ende alles wieder frei.
//   Fehlt das Paket, steht wie frueher das Standbild summon_<wesen>.png im Kreis.
// - Angriff: laeuft an, wenn ein Opfer feststeht (FigureStrike), gespiegelt zur Seite des Opfers. Tyrael, Castiel und Bobby zeigen denselben
//   Abschnitt einmal von selbst nach dem Auftritt: sie greifen niemanden an, dort steckt ihre eigene Geste.
// - Kreis: jede brennende Kerze laesst ihre Sternlinie und ihr Ringstueck glimmen, bei allen neutral. Erst wenn das Wesen kommt,
//   nimmt der Kreis dessen Farbe an: vorher verraet nichts, was kommt.
// - Segen: Lichter fliegen vom Kreis zum Gesegneten. Nur er selbst sieht sie, sonst verriete der Segen die Seite.

using System;
using System.Collections.Generic;
using System.Globalization;
using TheOtherRoles;
using UnityEngine;
using UnknownsAtlas;
using Object = UnityEngine.Object;
using Being = UnknownsHalloween.SummonBeing;

namespace UnknownsHalloween;

using UnknownsHalloween.Fast; // Time, Mathf, Vector2 ... of UnityMath.cs / UnityFast.cs win over UnityEngine

internal sealed partial class HollowmereWorld
{
    private const string FigureRes = "UnknownsHalloween.Resources.hw2026.summon_fig.";
    private const float FigureFps = 15f;

    /// <summary>Eine Bildfolge, die waehrend der Wiedergabe nachlaedt.</summary>
    private sealed class FrameStrip
    {
        internal string Key;
        internal Sprite[] Frames;
        internal int[] Ends;                       // letztes Bild je Abschnitt, 1-basiert
        internal float Ppm;
        internal Vector2 Pivot, Muzzle;
        internal bool HasMuzzle;
        internal float JetFrame = 3.5f;            // Angriffsbild, bei dem der Strahl losbricht
        private int _next;

        internal static FrameStrip Open(string key)
        {
            try
            {
                if (!HalloweenAssets.Exists(FigureRes + key + ".txt")) return null;
                var lines = System.Text.Encoding.UTF8.GetString(HalloweenAssets.Read(FigureRes + key + ".txt")).Split('\n');
                static float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
                var a = lines[0].Split(' ', StringSplitOptions.RemoveEmptyEntries);
                var s = new FrameStrip { Key = key, Frames = new Sprite[int.Parse(a[0])], Ppm = F(a[1]), Pivot = new Vector2(F(a[2]), F(a[3])) };
                s.Ends = Array.ConvertAll(lines[1].Split(' ', StringSplitOptions.RemoveEmptyEntries), x => int.Parse(x.Trim()));
                if (lines.Length > 2 && lines[2].Trim().Length > 0)
                {
                    var m = lines[2].Split(' ', StringSplitOptions.RemoveEmptyEntries);
                    s.Muzzle = new Vector2(F(m[0]), F(m[1])); s.HasMuzzle = true;
                    if (m.Length > 2) s.JetFrame = F(m[2]);
                }
                return s;
            }
            catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} summon figure {key}: {e.Message}"); return null; }
        }

        /// <summary>Laedt das naechste Bild; der Rest folgt in den naechsten Frames.</summary>
        internal void LoadNext()
        {
            while (_next < Frames.Length && Frames[_next] != null) _next++;
            if (_next < Frames.Length) Load(_next++);
        }

        internal Sprite At(int i)
        {
            i = Mathf.Clamp(i, 0, Frames.Length - 1);
            if (Frames[i] == null) Load(i);
            return Frames[i];
        }

        private void Load(int i)
        {
            string res = FigureRes + $"{Key}_{i:00}.png";
            if (!HalloweenAssets.Exists(res)) return;
            var tex = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            tex.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
            if (!ImageConversion.LoadImage(tex, HalloweenAssets.Read(res), false)) { Object.Destroy(tex); return; }
            tex.wrapMode = TextureWrapMode.Clamp;
            try { tex.Compress(false); } catch { }
            tex.Apply(false, true);
            var sp = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), Pivot, Ppm);
            sp.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
            Frames[i] = sp;
        }

        internal void Free()
        {
            for (int i = 0; i < Frames.Length; i++)
            {
                if (Frames[i] == null) continue;
                var tex = Frames[i].texture;
                Object.Destroy(Frames[i]);
                if (tex != null) Object.Destroy(tex);
                Frames[i] = null;
            }
            _next = 0;
        }
    }

    private FrameStrip _fig, _jetStrip, _hitStrip;
    private SpriteRenderer _jetSr, _hitSr;
    private float _strikeAt = -10f, _jetAt = -10f, _hitAt = -10f, _figSpark, _igniteAt = -10f;
    private bool _figFlip;
    private readonly SpriteRenderer[] _arms = new SpriteRenderer[5];
    private readonly float[] _armLitAt = new float[5], _armOffAt = new float[5];
    private readonly Color[] _armTint = new Color[5];
    private const float ArmFade = 0.45f;            // so lange verglueht der Kreis, wenn die Kerzen ausgehen
    private static readonly Sprite[] ArmSprites = new Sprite[5];
    private readonly List<(SpriteRenderer Sr, float Born, Vector2 From, Vector2 Bend)> _blessLights = new();
    private Color _blessColor;

    // ------------------------------------------------------------------ Figur

    /// <summary>Beim Auftritt: Bildfolge oeffnen. false = kein Paket, das alte Standbild bleibt.</summary>
    private bool FigureStart(Being being)
    {
        FigureFree();
        _strikeAt = _jetAt = _hitAt = -10f;
        _figFlip = false;
        _igniteAt = Time.time;
        if (being == Being.ShadowPact) return false;
        _fig = FrameStrip.Open(BeingKey[(int)being]);
        if (_fig == null) return false;
        _jetStrip = FrameStrip.Open(BeingKey[(int)being] + "_jet");
        _hitStrip = FrameStrip.Open(BeingKey[(int)being] + "_hit");
        if (being is Being.Tyrael or Being.Castiel or Being.Bobby) _strikeAt = Time.time + _fig.Ends[0] / FigureFps;
        _beingSr.sprite = _fig.At(0);
        _beingSr.flipX = false;
        _beingSr.color = Color.white;
        _beingSr.transform.localScale = Vector3.one;
        _beingSr.transform.localPosition = new Vector3(RitualAt.x, RitualAt.y, GraveyardWorld.Depth(RitualAt.y - 0.2f));
        FigureQuake(0.45f, 0.45f);
        return true;
    }

    private void FigureFree()
    {
        if (_beingSr != null) { _beingSr.sprite = null; _beingSr.flipX = false; }
        if (_jetSr != null) { _jetSr.sprite = null; _jetSr.gameObject.SetActive(false); }
        if (_hitSr != null) { _hitSr.sprite = null; _hitSr.gameObject.SetActive(false); }
        _fig?.Free(); _jetStrip?.Free(); _hitStrip?.Free();
        _fig = _jetStrip = _hitStrip = null;
        foreach (var l in _blessLights) if (l.Sr != null) Object.Destroy(l.Sr.gameObject);
        _blessLights.Clear();
    }

    /// <summary>Zeichnet die Figur; t = Sekunden seit dem Auftritt, dur = ab hier sinkt sie ab.</summary>
    private void FigureTick(float now, float t, float dur)
    {
        _fig.LoadNext();
        if (_fig.Frames[^1] != null) { _jetStrip?.LoadNext(); _hitStrip?.LoadNext(); }
        int a = _fig.Ends[0], b = _fig.Ends[1], c = _fig.Ends[2], d = _fig.Ends[3];
        float strike = now - _strikeAt;
        int f;
        if (t >= dur) f = Mathf.Min(d - 1, c + (int)((t - dur) * FigureFps));
        else if (strike >= 0f && strike * FigureFps < c - b) f = b + (int)(strike * FigureFps);
        else
        {
            f = (int)(t * FigureFps);
            if (f >= a)                                                // Stand: ruhiger, zwei Sekunden je Atemzug, beginnt nach Auftritt und Angriff vorn
            {
                float rest = strike < 0f ? 0f : Mathf.Min(t - a / FigureFps, strike - (c - b) / FigureFps);
                f = a + (int)(Mathf.Max(0f, rest) * 12f) % (b - a);
            }
            if (strike >= 0f) _figFlip = false;
        }
        if (_beingSr.Alive())
        {
            _beingSr.SetSprite(_fig.At(f));
            if (_beingSr.flipX != _figFlip) _beingSr.flipX = _figFlip;
        }
        if (_jetSr.Alive() && _jetStrip != null)
        {
            int j = (int)((now - _jetAt) * FigureFps);
            bool on = now >= _jetAt && j < _jetStrip.Frames.Length;
            _jetSr.SetOn(on);
            if (on) _jetSr.SetSprite(_jetStrip.At(j));
        }
        if (_hitSr.Alive() && _hitStrip != null)
        {
            int j = (int)((now - _hitAt) * FigureFps);
            bool on = now >= _hitAt && j < _hitStrip.Frames.Length;
            _hitSr.SetOn(on);
            if (on) _hitSr.SetSprite(_hitStrip.At(j));
        }
        if (now >= _figSpark && t < dur)                               // Funken steigen aus dem Schacht
        {
            _figSpark = now + (t < 1.4f ? 0.03f : 0.16f);
            var g = BeingGlow[(int)_being];
            Spawn(_sparkSprite ??= PaintSpark(), RitualAt + new Vector2(UnityEngine.Random.Range(-0.8f, 0.8f), UnityEngine.Random.Range(-0.35f, 0.3f)),
                new Vector2(UnityEngine.Random.Range(-0.25f, 0.25f), UnityEngine.Random.Range(0.8f, t < 1.4f ? 3.2f : 1.5f)), Color.Lerp(g, Color.white, 0.35f), 0f, 1.1f);
        }
    }

    /// <summary>Ein Opfer steht fest (jeder Client): das Wesen schlaegt zu ihm hin zu. Liefert, wann der Strahl trifft (ab dann ist
    /// die Leiche verkohlt) und wann er endet (ab dann raucht sie, sonst laege der Rauch als grauer Fleck im Feuer).</summary>
    private (float Hit, float Smoke) FigureStrike(byte pid)
    {
        float now = Time.time;
        if (_fig == null || _summonAt < 0f) return (now, now);
        var p = PlayerById(pid);
        if (p == null) return (now, now);
        Vector2 at = p.GetTruePosition();
        _figFlip = at.x < RitualAt.x;
        // Ausholen ist kurz: der Tod selbst wartet nicht. Kommt er noch im Auftritt (Geist sofort, Daemonen ab 1 s), folgt der Schlag gleich darauf.
        _strikeAt = Mathf.Max(Time.time - 2f / FigureFps, _summonAt + _fig.Ends[0] / FigureFps);
        FigureQuake(0.25f, 0.3f);
        float smoke = now;
        if (_hitStrip != null && _ritualRoot != null)
        {
            _hitSr = _hitSr != null ? _hitSr : FxRenderer("SummonHit");
            _hitSr.transform.localPosition = new Vector3(at.x, at.y - 0.05f, GraveyardWorld.Depth(at.y - 0.35f));
            _hitAt = now;
            smoke = now + (_hitStrip.Frames.Length - 4) / FigureFps;
        }
        if (_jetStrip == null || !_fig.HasMuzzle || _ritualRoot == null) return (now, smoke);
        _jetSr = _jetSr != null ? _jetSr : FxRenderer("SummonJet");
        var from = RitualAt + new Vector2(_figFlip ? -_fig.Muzzle.x : _fig.Muzzle.x, _fig.Muzzle.y);
        var to = at + new Vector2(0f, 0.35f);
        float len = Mathf.Max(0.5f, Vector2.Distance(from, to));
        _jetSr.transform.localPosition = new Vector3(from.x, from.y, GraveyardWorld.Depth(Mathf.Min(RitualAt.y, at.y) - 0.6f));
        _jetSr.transform.localRotation = Quaternion.Euler(new Vector3(0f, 0f, Mathf.Atan2(to.y - from.y, to.x - from.x) * Mathf.Rad2Deg));
        _jetSr.transform.localScale = new Vector3(len / 1.6f, Mathf.Clamp(len / 1.6f, 0.75f, 1.1f), 1f);    // Strahl im Bild: 1,6 m bis zum Kern der Spitze
        _jetAt = _strikeAt + _fig.JetFrame / FigureFps;
        return (_jetAt + 3f / FigureFps, _jetAt + (_jetStrip.Frames.Length - 2) / FigureFps);
    }

    private SpriteRenderer FxRenderer(string name)
    {
        var go = new GameObject(name) { layer = _root.gameObject.layer };
        go.transform.SetParent(_ritualRoot, false);
        return go.AddComponent<SpriteRenderer>();
    }

    private static PlayerControl PlayerById(byte pid)
    {
        foreach (var p in PlayerControl.AllPlayerControls.ToArray()) if (p != null && p.PlayerId == pid) return p;
        return null;
    }

    /// <summary>Der Boden bebt, nur fuer Spieler in der Naehe und ohne Einfluss auf Sicht oder Bewegung.</summary>
    private static void FigureQuake(float secs, float power)
    {
        try
        {
            var lp = PlayerControl.LocalPlayer;
            if (lp == null || HalloweenPlugin.Calm || !HudManager.InstanceExists || HudManager.Instance.PlayerCam == null) return;
            float k = Mathf.Clamp01(1.2f - Vector2.Distance(lp.GetTruePosition(), RitualAt) / 9f);
            if (k > 0.05f) HudManager.Instance.PlayerCam.ShakeScreen(secs, power * k);
        }
        catch { }
    }

    // ------------------------------------------------------------------ Kreis

    private void CircleBuild()
    {
        for (int k = 0; k < 5; k++)
        {
            var arm = CircleArt($"ritual_arm_{k}.png") ?? (ArmSprites[k] ??= PaintArm(k));
            var go = new GameObject($"RitualArm_{k}") { layer = _root.gameObject.layer };
            go.transform.SetParent(_ritualRoot, false);
            go.transform.localPosition = new Vector3(RitualAt.x, RitualAt.y, GraveyardWorld.AtlasMuseumBuilderFloorZ - 1.45f);
            _arms[k] = go.AddComponent<SpriteRenderer>();
            _arms[k].sprite = arm;
            _armLitAt[k] = _armOffAt[k] = -10f;
            go.SetActive(false);
        }
        _igniteAt = -10f;
    }

    private void CircleLit(int k, bool lit)
    {
        if (lit) _armLitAt[k] = Time.time; else _armOffAt[k] = Time.time;
        if (lit && _arms[k] != null) _arms[k].gameObject.SetActive(true);      // aus: CircleTick laesst die Linie vergluehen
    }

    private void CircleTick(float now)
    {
        var warm = new Color(1f, 0.62f, 0.25f);
        bool running = SummonRunning;
        float since = now - _igniteAt;
        for (int k = 0; k < 5; k++)
        {
            if (!_arms[k].Alive()) continue;
            if (!_ritualLit[k])
            {
                if (_armOffAt[k] < 0f) continue;
                float left = 1f - (now - _armOffAt[k]) / ArmFade;
                if (left > 0f) { var o = _armTint[k]; _arms[k].SetTint(new Color(o.r, o.g, o.b, o.a * left)); }
                else { _armOffAt[k] = -10f; _arms[k].gameObject.SetActive(false); }
                continue;
            }
            float u = now - _armLitAt[k];
            float grow = Mathf.Clamp01(u / 0.35f);
            var c = warm;
            float al = grow * (0.55f + 0.45f * Mathf.Clamp01(1f - u / 0.9f) + 0.06f * Mathf.Sin(now * 3.1f + k));
            if (running)
            {
                var g = BeingGlow[(int)_being];
                c = Color.Lerp(Color.white, g, Mathf.Clamp01(since / 0.5f));                  // zuendet weiss, faellt in die Farbe des Wesens
                al = 0.75f + 0.25f * Mathf.Clamp01(1f - since / 0.8f) + 0.08f * Mathf.Sin(now * 6f + k * 1.3f);
            }
            _arms[k].SetTint(_armTint[k] = new Color(c.r, c.g, c.b, Mathf.Clamp01(al)));
        }
    }

    /// <summary>Kerzen waehrend der Beschwoerung: beim Auftritt und beim Schlag ducken sich die Flammen fast weg und schlagen wieder hoch,
    /// dazwischen brennen sie unruhig in der Farbe des Wesens. Nur Anzeige, das Licht im Raum bleibt unberuehrt.</summary>
    private (Color Glow, int Wild) CandleSummon(float now, int k)
    {
        float gust = Mathf.Max(Gust(now - _igniteAt - k * 0.05f, 1.3f), Gust(now - _strikeAt - 0.15f - k * 0.04f, 0.8f));
        var c = Color.Lerp(Color.white, BeingGlow[(int)_being], 0.55f);
        float al = 0.78f + 0.12f * Mathf.Sin(now * 13f + k * 1.7f) + 0.10f * Mathf.Sin(now * 29f + k * 2.9f);
        return (new Color(c.r, c.g, c.b, Mathf.Clamp01(al * (1f - 0.9f * gust))), gust > 0.05f ? 2 : 1);
    }

    /// <summary>Windstoss: in 0,1 s da, faellt ueber dur zitternd ab. 0 = nichts.</summary>
    private static float Gust(float t, float dur) =>
        t < 0f || t > dur ? 0f : Mathf.Clamp01(t / 0.1f) * (1f - t / dur) * (0.75f + 0.25f * Mathf.Sin(t * 40f));

    /// <summary>Glut von Kerze k: die Sternlinie zur naechsten Kerze der Reihe und das Fuenftel des Aussenrings um sie herum.</summary>
    private static Sprite PaintArm(int k)
    {
        const float ppm = 80f;
        float rx = StarRx * 1.16f, ry = StarRy * 1.16f;
        int w = Mathf.CeilToInt((rx + 0.3f) * 2f * ppm), h = Mathf.CeilToInt((ry + 0.3f) * 2f * ppm);
        Vector2 Tip(int i)
        {
            float a = Mathf.PI / 2f + i * 2f * Mathf.PI * 2f / 5f;
            return new Vector2(StarRx * Mathf.Cos(a), StarRy * Mathf.Sin(a));
        }
        Vector2 a0 = Tip(k), a1 = Tip(k + 1);
        float mid = Mathf.PI / 2f + k * 2f * Mathf.PI * 2f / 5f;
        var px = new Color32[w * h];
        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++)
            {
                var p = new Vector2((x + 0.5f - w / 2f) / ppm, (y + 0.5f - h / 2f) / ppm);
                float d = SegDist(p, a0, a1);
                float ang = Mathf.Atan2(p.y / ry, p.x / rx) - mid;
                ang -= Mathf.Round(ang / (2f * Mathf.PI)) * 2f * Mathf.PI;
                if (Mathf.Abs(ang) <= Mathf.PI / 5f)
                    d = Mathf.Min(d, Mathf.Abs(Mathf.Sqrt(p.x * p.x / (rx * rx) + p.y * p.y / (ry * ry)) - 1f) * ry);
                float core = Mathf.Clamp01(1.4f - d / 0.022f), glow = Mathf.Clamp01(1f - d / 0.16f);
                float v = Mathf.Max(core, 0.45f * glow * glow);
                px[y * w + x] = new Color32(255, 255, 255, (byte)(255f * v));
            }
        var tex = new Texture2D(w, h, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
        tex.SetPixels32(px);
        tex.Apply(false, true);
        tex.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
        var sp = Sprite.Create(tex, new Rect(0, 0, w, h), new Vector2(0.5f, 0.5f), ppm);
        sp.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
        return sp;
    }

    // ------------------------------------------------------------------ Segen (nur beim Gesegneten selbst)

    private void BlessLights(byte kind)
    {
        var lp = PlayerControl.LocalPlayer;
        if (lp == null || _ritualRoot == null) return;
        _blessColor = kind == 2 ? BeingGlow[(int)Being.ShadowPact] : kind == 1 ? BeingGlow[(int)Being.Castiel] : BeingGlow[(int)_being];
        Vector2 me = lp.GetTruePosition(), dir = RitualAt - me;
        float far = Mathf.Min(6f, dir.magnitude);                      // weit weg: die Lichter kommen von draussen ins Bild
        var from = far < 0.05f ? me : me + dir.normalized * far;
        for (int i = 0; i < 9; i++)
        {
            var go = new GameObject("BlessLight") { layer = _root.gameObject.layer };
            go.transform.SetParent(_ritualRoot, false);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = _puffSprite ??= PaintPuff();
            sr.color = new Color(1f, 1f, 1f, 0f);
            _blessLights.Add((sr, Time.time + 0.9f + i * 0.09f, from + new Vector2(0f, 0.9f),
                new Vector2(UnityEngine.Random.Range(-1.3f, 1.3f), UnityEngine.Random.Range(0.2f, 1.5f))));
        }
    }

    private void BlessTick(float now)
    {
        if (_blessLights.Count == 0) return;
        var lp = PlayerControl.LocalPlayer;
        for (int i = _blessLights.Count - 1; i >= 0; i--)
        {
            var (sr, born, from, bend) = _blessLights[i];
            float t = (now - born) / 0.8f;
            if (!sr.Alive() || lp == null || t > 1.45f)
            {
                if (sr.Alive()) Object.Destroy(sr.gameObject);
                _blessLights.RemoveAt(i);
                continue;
            }
            if (t < 0f) continue;
            Vector2 to = lp.GetTruePosition() + new Vector2(0f, 0.45f);
            float u = Mathf.Clamp01(t); u = u * u * (3f - 2f * u);
            var p = Vector2.Lerp(from, to, u) + bend * (4f * u * (1f - u) * 0.6f);
            float end = Mathf.Clamp01((t - 1f) / 0.45f);              // angekommen: Lichtschein um den Spieler, verblasst
            float size = end > 0f ? 0.7f + 2.6f * end : 0.55f;
            sr.SetLocalPos(new Vector3(p.x, p.y, GraveyardWorld.Depth(p.y - 2f)));
            sr.SetScale(new Vector3(size, size, 1f));
            sr.SetTint(new Color(_blessColor.r, _blessColor.g, _blessColor.b, Mathf.Clamp01(t * 6f) * (end > 0f ? 0.35f * (1f - end) : 0.95f)));
        }
    }
}
