// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
//
// HollowmereWorld.Angel - Weeping Angels in Hollowmere Manor (User 2026-10-24, Vorbild Doctor Who): die Brunnenfigur im
// Fountain Court (Art brunnen_blut) und die Engel auf dem Friedhof der grossen Manor (Art weeping_angel, statt der
// Grabsteine). Grundpose: Haende vor den Augen.
//
// Aggressivitaet (User 25.10., pro Spieler und Engel): jeder Engel hat mit jedem lebenden Spieler einen eigenen Wert.
// - in Sichtweite (Bildausschnitt um den Spieler, Lichtradius, keine Wand dazwischen), aber der Spieler schaut weg
//   (Blickrichtung des Crewmates links/rechts, der Engel steht hinter ihm): der Wert steigt, der Engel geht Stufe fuer
//   Stufe von "Haende vor den Augen" ueber "starrt an" (turn) zu "greift an" (step);
// - angeschaut: der Wert faellt auf 0 und steigt danach neu (1,6 pro Sekunde), springt also nicht sofort wieder hoch;
// - global (User 25.10.): schaut IRGENDEIN lebender Spieler einen Engel an, steht er fuer alle mit den Haenden vor den
//   Augen da und toetet niemanden; sonst zeigt er allen die Stufe des hoechsten Werts, den ein Spieler mit ihm hat;
// - Sichtweite fuer alle wie ein normaler Crewmate (Impostor und Rollen mit mehr Sicht sehen nicht weiter);
// - gar nicht in Sichtweite (auch im Vent, auf der Leiter, tot): der Wert sinkt langsam, er regt sich wieder ab.
// Der Host rechnet die Werte fuer alle Spieler, jeder Client dieselbe Formel fuer den eigenen Spieler und zeigt die Pose
// danach (nichts wird gesendet; Tauschbilder "Prop/<art>/<x>/<y>/turn|step", gen_villa PROP_VARIANTS).
//
// Angriff (Host-autoritativ, Option 1951 "Weeping Angels Attack", Standard an): voller Wert, weggeschaut und hoechstens
// 1,5 m entfernt -> "zurueck in die Zeit geschickt": Tod ueber TORs UncheckedMurderPlayer wie beim Pentagramm, ohne Schild,
// ohne Erstkill-Schild, ohne Bait-Selbstbericht; die Rollenzeile sagt "sent back in time". Weiter weg bleibt der Engel in
// der Angriffspose, bis man naeher kommt oder er sich abregt. Das Opfer sieht die Kill-Szene seines Engels
// (hk_angel_a<n>_*). RPC Modul 236 Sub 10 (Host -> alle, vor dem Kill). Ist die Option aus, wechseln nur die Posen.

using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using TheOtherRoles;
using UnityEngine;
using UnknownsCollection;
using static TheOtherRoles.TheOtherRoles;

namespace UnknownsHalloween;

using UnknownsHalloween.Fast; // Time, Mathf, Vector2 ... of UnityMath.cs / UnityFast.cs win over UnityEngine

internal sealed partial class HollowmereWorld
{
    public static CustomOption AngelAttack, AngelBehaviour, AngelTimeBodies;

    // 28.10. (Feedback eines Mitspielers n26/n27): Verhalten 1 "Awaken" = jeder Engel hat einen Aufwach-Timer (5 s, solange ihn jemand
    // sieht und niemand ihn anschaut), dann im Sekundentakt Stufe 1 -> 3 und bleibt wach bis zum Meeting; Verhalten 2 "Stages" =
    // Stufen im 2-s-Takt, angeschaut geht es im selben Takt zurueck (3 -> 2 -> 1). In beiden toetet Stufe 3 im kleinen Radius
    // (1 m) jeden, der den Engel gerade nicht ansieht. Bobby (Beschwoerung) laesst alle Engel bis zum naechsten Meeting schlafen.
    private const float AngelWakeSecs = 5f, AngelSmallReach = 1.0f;
    private float[] _slotLevel = Array.Empty<float>();   // Awaken: Sekunden seit dem Wecken (-x = Timer laeuft), Stages: Stufe 0..2
    private bool[] _slotAwake = Array.Empty<bool>();
    internal bool AngelsAsleep;                           // Bobby
    private static int AngelMode { get { try { return AngelBehaviour == null ? 0 : AngelBehaviour.getSelection(); } catch { return 0; } } }
    internal const byte SubAngelVictim = 10;     // [spieler]  Host -> alle, vor dem Kill

    private sealed class AngelSlot
    {
        public readonly List<PropVar> Props = new();
        public Vector2 Pos;                     // Mitte der Standlinie; Abstand und Blickrichtung messen dagegen
        public string Pose;                     // null = Haende vor den Augen
        public Vector2 Home;                    // Platz laut Karte (Meeting: zurueck dorthin)
        public bool Movable;                    // Friedhofsengel springen, die Brunnenfigur nicht (HollowmereWorld.AngelMove.cs)
        public int Variant = 1;                 // a1..a4 (Kill-Szene)
        public float NextJump;
        public Collider2D Collider;             // wandert mit (statt des Glass-Kolliders von Atlas)
        public Vector2 ColliderSize, ColliderOffset;
        public UnityEngine.Vector2[] ColliderPoints;        // shape of the pedestal relative to Pos (round pedestals), null = box
        public bool Blend;                      // drawn in-between pictures are there (HollowmereWorld.AngelBlend.cs)
        public int ChainAt;                     // picture shown now: place in AngelChain
        public float ChainNext, ChainSecs;      // time of the next picture, seconds per picture
    }

    private enum AngelSight { Hidden, Away, Watched }

    private readonly List<PropVar> _angels = new(), _graveAngels = new();
    private readonly List<AngelSlot> _slots = new();
    private readonly Dictionary<(byte Player, int Slot), float> _aggro = new();   // alle Spieler, auf jedem Client
    private float _nextAngelTick;
    private bool[] _angelWatched = Array.Empty<bool>();   // je Engel: schaut gerade irgendein lebender Spieler hin
    private bool _angelErrorLogged, _angelMeeting;
    private static readonly HashSet<byte> AngelVictims = new();

    // Brunnenfigur: Plan 31,0 / 31,05 = Brunnenmitte
    private static readonly Vector2 FountainAngel = new(31.0f - 17.0f, 14.0f - 31.05f);

    private const float AngelReach = 1.5f;       // Meter, nur fuer den Kill (25.10.: 3 m war zu weit)
    private const float AngelStareAt = 3f;       // Wert ab "starrt an" (turn)
    private const float AngelStepAt = 6f;        // Wert ab "greift an" (step)
    private const float AngelKillAt = 8f;        // voller Wert: Kill in Reichweite; hoeher steigt er nicht
    private const float AngelGainAway = 1.6f;    // pro Sekunde, sichtbar und weggeschaut (Anstarren ~2 s, Angriff ~4 s, Kill 5 s)
    private const float AngelGainWatched = 0.4f; // pro Sekunde, angeschaut (Pose steht, Wert waechst)
    private const float AngelCalm = 0.5f;        // pro Sekunde ausser Sicht (von voll bis ruhig 16 s)
    private const float AngelTickEvery = 0.2f;

    // Engel-Varianten (User 25.10.): vier Gestalten (a1 Trauerengel, a2 verhuellter Engel, a3 Putte, a4 Ruinenengel), je mit
    // eigenen Karten-Posen (in den Atlanten, je Platz eigene Rechtecke) und eigener Kill-Szene hk_angel_a<n>_*. Die Friedhofs-
    // engel bekommen reihum eine Variante, sortiert nach Position (x, dann y): rechnet jeder Client gleich, ohne RPC. Der
    // Brunnenengel ist a1. tools: villa_qwen/angel_scene.py (GPT-Schluesselbilder, "Blink"-Ablauf mit drei Blitzen).
    private const int AngelVariants = 4;
    private static readonly List<(Vector2 Pos, int Variant)> AngelVariantAt = new();

    /// <summary>Kill-Szene des Engels, der dem Opfer am naechsten steht (aktuelle Position, die Engel wandern).</summary>
    private static string AngelSceneFor(Vector2 victim)
    {
        int v = 1; float best = float.MaxValue;
        var now = _current != null && _current._slots.Count > 0 ? _current._slots.Select(s => (s.Pos, s.Variant)).ToList() : AngelVariantAt;
        foreach (var (pos, variant) in now)
        {
            float d = (pos - victim).sqrMagnitude;
            if (d < best) { best = d; v = variant; }
        }
        return $"angel_a{v}";
    }

    private static bool AngelAttackOn { get { try { return AngelAttack == null || AngelAttack.getBool(); } catch { return true; } } }

    private void AngelReset()
    {
        AngelMoveReset();
        _angelMeeting = false;
        _slots.Clear();
        _aggro.Clear();
        AngelVictims.Clear();
        if (_angels.Count > 0)
        {
            var s = new AngelSlot { Pos = FountainAngel, Home = FountainAngel };
            s.Props.AddRange(_angels);
            _slots.Add(s);
        }
        foreach (var pv in _graveAngels)
        {
            var s = new AngelSlot { Pos = pv.Pos, Home = pv.Pos, Movable = true };
            s.Props.Add(pv);
            _slots.Add(s);
        }
        foreach (var s in _slots) SetPose(s, null);
        AngelVariantAt.Clear();
        if (_angels.Count > 0) AngelVariantAt.Add((FountainAngel, 1));
        int i = 0;
        // gerundet wie compose.py (3 Dezimalen der Platz-Schluessel): Float-Rauschen in einer Spalte darf die Reihenfolge nicht drehen
        foreach (var pv in _graveAngels.OrderBy(p => Mathf.Round(p.Pos.x * 100f)).ThenBy(p => Mathf.Round(p.Pos.y * 100f)))
            AngelVariantAt.Add((pv.Pos, i++ % AngelVariants + 1));
        foreach (var s in _slots)
            foreach (var (pos, variant) in AngelVariantAt) if ((pos - s.Home).sqrMagnitude < 0.01f) { s.Variant = variant; break; }
        FixSharedPoseSprites();
        AngelBlendReset();
        VortexLoad();
        if (_slots.Count > 0)
            HalloweenPlugin.Logger.LogInfo($"{LogPrefix} weeping angels: {_slots.Count} (attack {(AngelAttackOn ? "on" : "off")})");
    }

    /// <summary>30.10. (Feedback "Turned into other angel"): gen_villa legte gleich gezeichnete Tauschbilder zweier Friedhofsengel
    /// in EIN Atlas-Rechteck, compose.py malte danach nur eine Gestalt hinein (grosse Manor: "step" von 24,8/-3,45 und 27,3/-11,45).
    /// Ein Engel wechselte deshalb beim Angriff die Gestalt. Ohne neue Atlanten: teilt sich ein Pose-Bild Engel verschiedener
    /// Gestalt, nimmt jeder das Bild eines Engels derselben Gestalt, dessen Bild nur ihm gehoert (gleiche Groesse und Anker).</summary>
    private void FixSharedPoseSprites()
    {
        var grave = _slots.Where(s => s.Movable && s.Props.Count == 1 && s.Props[0].Sr != null).ToList();
        int fixedCount = 0;
        foreach (var pose in new[] { "turn", "step" })
        {
            Sprite Get(AngelSlot s) => s.Props[0].Vars.TryGetValue(pose, out var sp) ? sp : null;
            static bool Same(Sprite a, Sprite b) => a != null && b != null && a.texture == b.texture && a.textureRect == b.textureRect;
            bool Shared(AngelSlot s) => grave.Any(o => o != s && o.Variant != s.Variant && Same(Get(o), Get(s)));
            var bad = grave.Where(Shared).ToList();
            var swap = new List<(AngelSlot Slot, Sprite Sprite)>();
            foreach (var s in bad)
            {
                var donor = grave.FirstOrDefault(o => o != s && o.Variant == s.Variant && Get(o) != null && !bad.Contains(o));
                if (donor != null) swap.Add((s, Get(donor)));
                else HalloweenPlugin.Logger.LogWarning($"{LogPrefix} angel at {s.Home.x:F2}/{s.Home.y:F2}: shared '{pose}' image, no donor of variant a{s.Variant}");
            }
            foreach (var (s, sp) in swap) { s.Props[0].Vars[pose] = sp; fixedCount++; }
        }
        if (fixedCount > 0) HalloweenPlugin.Logger.LogInfo($"{LogPrefix} weeping angels: {fixedCount} shared pose image(s) replaced by the same variant");
    }

    private void AngelTick()
    {
        if (_slots.Count == 0) return;
        float now = Time.time;
        if (MeetingHud.Instance.Alive() || ExileController.Instance.Alive())
        {
            foreach (var s in _slots) if (s.Pose != null) SetPose(s, null);
            _aggro.Clear();
            Array.Clear(_slotLevel, 0, _slotLevel.Length);
            Array.Clear(_slotAwake, 0, _slotAwake.Length);
            AngelsAsleep = false;                                          // Bobby wirkt bis zum Meeting
            if (!_angelMeeting) { _angelMeeting = true; BreakoutMeeting(); }   // Engel zurueck, Ausbruch vorbei (AngelMove.cs)
            return;
        }
        _angelMeeting = false;
        if (now < _nextAngelTick || _rewinding || _heldReporter != byte.MaxValue) return;   // nobody is hunted during a rewind
        _nextAngelTick = now + AngelTickEvery;
        AngelAggroTick();
        if (AngelsAsleep || AngelMode != 0)
        {
            for (int i = 0; i < _slots.Count; i++)
            {
                string pose = AngelsAsleep ? null : SlotPose(i);
                if (pose != _slots[i].Pose) SetPose(_slots[i], pose);
            }
            return;
        }
        // Bild, fuer alle gleich (User 25.10. "Engel global"): schaut irgendein lebender Spieler hin, Haende vor den Augen;
        // sonst die Stufe des hoechsten Werts, den ein Spieler mit diesem Engel hat
        for (int i = 0; i < _slots.Count; i++)
        {
            var s = _slots[i];
            float top = 0f;
            foreach (var kv in _aggro) if (kv.Key.Slot == i && kv.Value > top) top = kv.Value;
            string pose = i < _angelWatched.Length && _angelWatched[i] ? null : PoseFor(top);
            if (pose != s.Pose) SetPose(s, pose);
        }
    }

    /// <summary>Verhalten Awaken/Stages: Stufe je Engel (fuer alle gleich), jeder Client rechnet selbst, nur der Host toetet.</summary>
    private void SlotModeTick(List<PlayerControl> players, AngelSight[,] sights)
    {
        int mode = AngelMode;
        float dt = AngelTickEvery;
        for (int i = 0; i < _slots.Count; i++)
        {
            bool seenBy = false;
            for (int n = 0; n < players.Count; n++) if (sights[n, i] != AngelSight.Hidden) { seenBy = true; break; }
            if (mode == 1)
            {
                if (!_slotAwake[i])
                {
                    if (seenBy && !_angelWatched[i]) _slotLevel[i] += dt; else _slotLevel[i] = Mathf.Max(0f, _slotLevel[i] - dt * 0.5f);
                    if (_slotLevel[i] >= AngelWakeSecs) { _slotAwake[i] = true; _slotLevel[i] = 0f; }
                }
                else _slotLevel[i] += dt;                                  // Sekunden seit dem Aufwachen: 1 s Stufe 2, 2 s Stufe 3
            }
            else
            {
                if (_angelWatched[i]) _slotLevel[i] = Mathf.Max(0f, _slotLevel[i] - dt / 2f);
                else if (seenBy) _slotLevel[i] = Mathf.Min(2f, _slotLevel[i] + dt / 2f);
            }
            if (!AmHost || !AngelAttackOn) continue;
            var s = _slots[i];
            // nach dem Countdown gilt in jedem Modus die Ausbruch-Regel (User 30.10.), sonst die Stufe "step"
            bool rampage = _breakout == 2 && s.Movable;
            if (rampage ? _angelWatched[i] : SlotPose(i) != "step") continue;
            for (int n = 0; n < players.Count; n++)
            {
                var p = players[n];
                if (!p.Alive() || !p.Info().Alive() || p.Info().IsDead || p.inVent || p.onLadder) continue;
                if (rampage)
                {
                    if (!RampageCanKill(p, s)) continue;
                }
                else
                {
                    if (sights[n, i] == AngelSight.Watched) continue;
                    if (Vector2.Distance(p.TruePos(), s.Pos) > AngelSmallReach) continue;
                }
                KillByAngel(p);
                break;
            }
        }
    }

    /// <summary>Ausbruch (nach dem Countdown, Host): jeder in Reichweite, den der Engel sieht, auch Impostor. Dass niemand
    /// den Engel ansieht, prueft der Aufrufer.</summary>
    private static bool RampageCanKill(PlayerControl p, AngelSlot s)
    {
        if (p.inVent || p.onLadder || Vector2.Distance(p.TruePos(), s.Pos) > AngelReach) return false;
        return PointInSight(p.TruePos(), s.Pos + new Vector2(0f, 0.3f), 99f, 99f, 99f);
    }

    private string SlotPose(int i)
    {
        if (i >= _slotLevel.Length) return null;
        if (AngelMode == 1)
        {
            if (!_slotAwake[i]) return null;
            return _slotLevel[i] >= 2f ? "step" : _slotLevel[i] >= 1f ? "turn" : null;
        }
        return _slotLevel[i] >= 2f - 1e-3f ? "step" : _slotLevel[i] >= 1f ? "turn" : null;
    }

    private static void SetPose(AngelSlot s, string pose)
    {
        s.Pose = pose;
        AngelBlendStart(s);
    }

    private static string PoseFor(float aggro) => aggro >= AngelStepAt ? "step" : aggro >= AngelStareAt ? "turn" : null;

    private static float NextAggro(float aggro, AngelSight sight, float dt) => sight switch
    {
        AngelSight.Away => Mathf.Min(AngelKillAt, aggro + AngelGainAway * dt),
        AngelSight.Watched => Mathf.Min(AngelKillAt, aggro + AngelGainWatched * dt),
        _ => Mathf.Max(0f, aggro - AngelCalm * dt),
    };

    /// <summary>Wie steht der Spieler zum Engel? Tote, Spieler im Vent oder auf der Leiter zaehlen als ausser Sicht.</summary>
    private static AngelSight SightOf(PlayerControl p, AngelSlot s)
    {
        if (!p.Alive() || !p.Info().Alive() || p.Info().IsDead || p.Info().Disconnected || p.inVent || p.onLadder) return AngelSight.Hidden;
        if (!AngelInSight(p, s.Pos)) return AngelSight.Hidden;
        return LooksAway(p, s.Pos) ? AngelSight.Away : AngelSight.Watched;
    }

    /// <summary>Schaut der Spieler vom Engel weg? Blickrichtung = Ausrichtung des Crewmates (links/rechts); der Engel muss
    /// hinter ihm stehen. Steht er fast genau ueber oder unter ihm, zaehlt das als Hinsehen.</summary>
    private static bool LooksAway(PlayerControl p, Vector2 angel)
    {
        bool left;
        try { left = p.cosmetics.currentBodySprite.BodySprite.FlipX(); } catch { return false; }
        float dx = angel.x - p.TruePos().x;
        if (Mathf.Abs(dx) < 0.3f) return false;
        return left ? dx > 0f : dx < 0f;
    }

    /// <summary>Fuss oder Kopf im normalen gemeinsamen Bildausschnitt, in Lichtweite und ohne Wand dazwischen.
    /// Gameplay uses the standard 3-unit, 16:9 view for everyone: a spectator's zoom or a different window aspect
    /// must not freeze angels or change another player's aggression.</summary>
    private static bool AngelInSight(PlayerControl p, Vector2 feet)
    {
        var me = p.TruePos();
        const float halfH = 3f * 1.05f, halfW = halfH * (16f / 9f);
        float radius = CrewSightRadius() + 0.6f;
        return PointInSight(me, feet, halfW, halfH, radius) || PointInSight(me, feet + new Vector2(0f, 1.6f), halfW, halfH, radius);
    }

    /// <summary>Sicht eines normalen Crewmates (Lichtschalter, CrewLightMod), fuer alle Spieler gleich: Impostor und Rollen
    /// mit mehr Sicht (Lighter ...) sehen die Engel nicht weiter als ein Crewmate (User 25.10.).</summary>
    private static float CrewSightRadius()
    {
        try
        {
            var ship = ShipStatus.Instance;
            if (!ship.Alive()) return 6f;
            float lights = 1f;
            if (ship.Systems.ContainsKey(SystemTypes.Electrical))
            {
                var sw = ship.Systems[SystemTypes.Electrical].TryCast<SwitchSystem>();
                if (sw != null) lights = sw.Value / 255f;
            }
            return Mathf.Lerp(ship.MinLightRadius, ship.MaxLightRadius, lights) * GameOptionsManager.Instance.currentNormalGameOptions.CrewLightMod;
        }
        catch { return 6f; }
    }

    private static bool PointInSight(Vector2 me, Vector2 pt, float halfW, float halfH, float radius)
    {
        var d = pt - me;
        if (Mathf.Abs(d.x) > halfW || Mathf.Abs(d.y) > halfH || d.magnitude > radius) return false;
        try { return !PhysicsHelpers.AnythingBetween(me, pt, Constants.ShadowMask, false); } catch { return true; }
    }

    // ------------------------------------------------------------------ Werte aller Spieler (jeder Client), Angriff (Host)

    /// <summary>Jeder Client rechnet die Werte aller Spieler mit derselben Formel (das Replay zeigt sie fuer jeden); nur der
    /// Host toetet.</summary>
    private void AngelAggroTick()
    {
        EnsureMoveReady();
        // erst alle Blicke: schaut irgendein lebender Spieler einen Engel an, ist er fuer alle eingefroren (kein Kill)
        var players = Engine.Everyone.Where(p => p.Alive() && p.Info().Alive() && !p.Info().IsDead && !p.Info().Disconnected).ToList();
        if (_angelWatched.Length != _slots.Count) _angelWatched = new bool[_slots.Count];
        if (_slotLevel.Length != _slots.Count) { _slotLevel = new float[_slots.Count]; _slotAwake = new bool[_slots.Count]; }
        if (AngelsAsleep) { _aggro.Clear(); return; }
        Array.Clear(_angelWatched, 0, _angelWatched.Length);
        var sights = new AngelSight[players.Count, _slots.Count];
        for (int n = 0; n < players.Count; n++)
            for (int i = 0; i < _slots.Count; i++)
                sights[n, i] = SightOf(players[n], _slots[i]);
        BlinkTick(players, sights);                                          // nur wer gerade einen Engel im Blick hat
        for (int n = 0; n < players.Count; n++)
            for (int i = 0; i < _slots.Count; i++)
            {
                // Blinzeln (Host, AngelMove.cs): in diesem Tick zaehlt der Blick nicht
                if (sights[n, i] == AngelSight.Watched && _blinking.Contains(players[n].PlayerId)) sights[n, i] = AngelSight.Away;
                if (sights[n, i] == AngelSight.Watched) _angelWatched[i] = true;
            }
        if (AngelMode != 0) { SlotModeTick(players, sights); goto move; }
        var present = new HashSet<byte>();
        for (int n = 0; n < players.Count; n++)
        {
            var p = players[n];
            byte pid = p.PlayerId;
            present.Add(pid);
            for (int i = 0; i < _slots.Count; i++)
            {
                var s = _slots[i];
                var key = (pid, i);
                _aggro.TryGetValue(key, out float aggro);
                var sight = sights[n, i];
                // angeschaut (von irgendwem): zurueck auf 0 (User 25.10.), danach steigt er neu von unten
                aggro = _angelWatched[i] ? 0f : NextAggro(aggro, sight, AngelTickEvery);
                if (aggro <= 0f) _aggro.Remove(key); else _aggro[key] = aggro;
                if (!AmHost || !AngelAttackOn || _angelWatched[i]) continue;
                if (_breakout == 2 && s.Movable)
                {
                    if (!RampageCanKill(p, s)) continue;
                }
                else
                {
                    if (sight != AngelSight.Away || aggro < AngelKillAt) continue;
                    if (Vector2.Distance(p.TruePos(), s.Pos) > AngelReach) continue;
                }
                KillByAngel(p);
                present.Remove(pid);
                break;
            }
        }
        foreach (var k in _aggro.Keys.ToList()) if (!present.Contains(k.Player)) _aggro.Remove(k);
        move:
        // Spruenge und Zornpegel mit denselben Blicken (Tote dieses Ticks zaehlen nicht mehr als Ziel)
        var alive = new List<PlayerControl>();
        var keep = new List<int>();
        for (int n = 0; n < players.Count; n++)
            if (players[n].Alive() && players[n].Info().Alive() && !players[n].Info().IsDead) { alive.Add(players[n]); keep.Add(n); }
        var s2 = new AngelSight[alive.Count, _slots.Count];
        for (int n = 0; n < alive.Count; n++)
        {
            for (int i = 0; i < _slots.Count; i++) s2[n, i] = sights[keep[n], i];
        }
        AngelMoveHost(alive);
        WrathTick(alive, s2);
        BreakoutHostTick();
    }

    // ------------------------------------------------------------------ Round Replay (UTS, RoundReplayMarkers.cs)

    private static readonly string[] AngelVariantNames = { "Mourning angel", "Hooded angel", "Cherub", "Ruined angel" };

    /// <summary>Einmal beim Start: die Engel als Replay-Marker fuer UTS (AppDomain, ohne Verweis). Die Funktionen lesen die
    /// Welt der laufenden Runde; ausserhalb von Hollowmere liefern sie nichts.</summary>
    internal static void AngelReplayRegister()
    {
        try
        {
            AppDomain.CurrentDomain.SetData("UTS.ReplayMarkers.Layout", (Func<string>)AngelReplayLayout);
            AppDomain.CurrentDomain.SetData("UTS.ReplayMarkers.Values", (Func<byte, float[]>)AngelReplayValues);
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} replay markers not registered: {e.Message}"); }
    }

    private static string AngelReplayLayout()
    {
        var w = _current;
        if (w == null || w._slots.Count == 0) return null;
        var ci = System.Globalization.CultureInfo.InvariantCulture;
        var sb = new System.Text.StringBuilder("Weeping Angels: aggression");
        sb.Append('|').Append((AngelStareAt / AngelKillAt).ToString(ci)).Append('|').Append((AngelStepAt / AngelKillAt).ToString(ci));
        foreach (var s in w._slots)
        {
            int v = 1;
            foreach (var (pos, variant) in AngelVariantAt) if ((pos - s.Pos).sqrMagnitude < 0.01f) { v = variant; break; }
            sb.Append('\n').Append(AngelVariantNames[(v - 1) % AngelVariantNames.Length])
              .Append('|').Append(s.Pos.x.ToString(ci)).Append('|').Append(s.Pos.y.ToString(ci));
        }
        return sb.ToString();
    }

    private static float[] AngelReplayValues(byte pid)
    {
        var w = _current;
        if (w == null || w._slots.Count == 0) return null;
        float[] res = null;
        for (int i = 0; i < w._slots.Count; i++)
        {
            if (!w._aggro.TryGetValue((pid, i), out float a) || a <= 0f) continue;
            res ??= new float[w._slots.Count];
            res[i] = a / AngelKillAt;
        }
        return res;
    }

    private static void KillByAngel(PlayerControl p)
    {
        if (DixiProtects(p)) return;   // 05.11.: im Dixi versteckt
        try
        {
            byte pid = p.PlayerId;
            SendAngelVictim(pid);
            MarkAngelVictim(pid);
            bool freeplay = AmongUsClient.Instance.Alive() && AmongUsClient.Instance.NetworkMode == NetworkModes.FreePlay;
            if (freeplay) p.MurderPlayer(p, MurderResultFlags.Succeeded);
            else Helpers.MurderPlayer(p, p, false);
            HalloweenPlugin.Logger.LogInfo($"{LogPrefix} weeping angel sent {p.Info()?.PlayerName} back in time");
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} angel kill failed: {e.Message}"); }
    }

    // Opfer merken (alle Clients) und auf dem eigenen Client die Kill-Szene spielen
    private static void MarkAngelVictim(byte pid)
    {
        AngelVictims.Add(pid);
        try
        {
            var lp = PlayerControl.LocalPlayer;
            if (!lp.Alive() || lp.PlayerId != pid) return;
            int color = lp.Info().Alive() ? lp.Info().DefaultOutfit.ColorId : 0;
            string scene = AngelSceneFor(lp.TruePos());
            if (!HalloweenCostumes.PlayNamedScene(scene, color))
                HalloweenPlugin.Logger.LogInfo($"{LogPrefix} angel kill scene {scene} not delivered yet - no overlay");
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} angel scene failed: {e.Message}"); }
    }

    private static void SendAngelVictim(byte pid)
    {
        try
        {
            if (PlayerControl.LocalPlayer == null || AmongUsClient.Instance == null) return;
            var w = UCRpc.Begin(HollowmereIntro.RpcModule);
            w.Write(SubAngelVictim);
            w.Write(pid);
            AmongUsClient.Instance.FinishRpcImmediately(w);
        }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} angel send failed: {e.Message}"); }
    }

    private static void HandleAngelRpc(Hazel.MessageReader reader)
    {
        byte pid = reader.ReadByte();
        if (!UCRpc.RequireHost("Hollowmere.Angel")) return;
        MarkAngelVictim(pid);
    }

    private void AngelError(Exception e)
    {
        if (_angelErrorLogged) return;
        _angelErrorLogged = true;
        HalloweenPlugin.Logger.LogError($"{LogPrefix} weeping angels failed (logged once): {e}");
    }

    // ------------------------------------------------------------------ TOR-Nacharbeit (wie GraveyardWorld.Ritual)

    private static string _angelFirstKillBefore;
    private static System.Reflection.FieldInfo _angelFirstKillField;

    [HarmonyPatch(typeof(PlayerControl), nameof(PlayerControl.MurderPlayer))]
    private static class AngelMurderPatch
    {
        [HarmonyPriority(Priority.First)]
        public static void Prefix([HarmonyArgument(0)] PlayerControl target)
        {
            try
            {
                if (target == null || !AngelVictims.Contains(target.PlayerId)) return;
                _angelFirstKillField ??= AccessTools.Field(AccessTools.TypeByName("TheOtherRoles.TORMapOptions"), "firstKillName");
                _angelFirstKillBefore = _angelFirstKillField?.GetValue(null) as string;
            }
            catch { }
        }

        [HarmonyPriority(Priority.Last)]
        public static void Postfix(PlayerControl __instance, [HarmonyArgument(0)] PlayerControl target)
        {
            try
            {
                if (target == null || __instance == null || __instance.PlayerId != target.PlayerId || !AngelVictims.Contains(target.PlayerId)) return;
                if (string.IsNullOrEmpty(_angelFirstKillBefore) && _angelFirstKillField != null) _angelFirstKillField.SetValue(null, "");
                foreach (var k in Bait.active.Keys.ToList()) if (k.player != null && k.player.PlayerId == target.PlayerId) Bait.active.Remove(k);
            }
            catch { }
        }
    }

    // Kein Vanilla-Overlay ("toetet sich selbst"); die Szene spielt MarkAngelVictim.
    [HarmonyPatch(typeof(KillOverlay), nameof(KillOverlay.ShowKillAnimation), typeof(NetworkedPlayerInfo), typeof(NetworkedPlayerInfo))]
    private static class AngelOverlayPatch
    {
        [HarmonyPriority(Priority.First)]
        public static bool Prefix([HarmonyArgument(0)] NetworkedPlayerInfo killer, [HarmonyArgument(1)] NetworkedPlayerInfo victim)
        {
            try
            {
                if (killer != null && victim != null && killer.PlayerId == victim.PlayerId && AngelVictims.Contains(victim.PlayerId)) return false;
            }
            catch { }
            return true;
        }
    }

    // Wie DemonVictims: nur fuer die laufende Runde, sonst greifen die Patches hier nach einem Kartenwechsel
    // an fremden Selbst-Toden derselben Spieler-Id.
    [HarmonyPatch(typeof(RPCProcedure), nameof(RPCProcedure.resetVariables))]
    private static class AngelVictimsResetPatch
    {
        public static void Postfix() => AngelVictims.Clear();
    }

    [HarmonyPatch(typeof(AmongUsClient), nameof(AmongUsClient.OnGameJoined))]
    private static class AngelVictimsLobbyPatch
    {
        public static void Postfix() => AngelVictims.Clear();
    }

    [HarmonyPatch(typeof(RoleInfo), nameof(RoleInfo.GetRolesString))]
    private static class AngelRoleStringPatch
    {
        public static void Postfix(PlayerControl p, ref string __result)
        {
            try
            {
                if (AngelVictims.Count == 0 || p == null || __result == null || !AngelVictims.Contains(p.PlayerId) || p.Data == null || !p.Data.IsDead) return;
                int i = __result.IndexOf(" - killed by ", StringComparison.Ordinal);
                if (i >= 0) __result = __result.Substring(0, i) + " - <color=#9FB4C7>sent back in time</color>";
            }
            catch { }
        }
    }
}
