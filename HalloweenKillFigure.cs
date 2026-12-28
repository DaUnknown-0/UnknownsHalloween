// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.

/*
 * HalloweenKillFigure - the victim of a kill cutscene is the player's real in-game figure (User 2026-12-26: "am besten,
 * wenn der tatsaechliche Skin von Ingame verwendet wird").
 *
 * The drawn scenes bring no picture of the victim. Instead the scene's package holds a track, hk_<key>_figur.txt, one
 * line per frame:  frame x y height rotation sx sy flip alpha r g b anim
 *   x y       foot point in stage pixels (1280 x 800, y down)     height  soles to crown without hat, stage pixels
 *   rotation  degrees, counter-clockwise, about the foot point    sx sy   squash and stretch
 *   r g b     light or charring, multiplied                       anim    unused, always 0: running is hops in the track
 * The figure is the game's own PoolablePlayer with the victim's colour, hat, skin and visor. It is drawn above the "back"
 * and victim layers and below "front" and "glow". A scene without a track plays exactly as before.
 */

using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using UnityEngine;

namespace UnknownsHalloween {
    using UnknownsHalloween.Fast; // Time, Mathf, Vector2 ... of UnityMath.cs / UnityFast.cs win over UnityEngine

    internal static class HalloweenKillFigure {
        private const float StageW = 1280f, StageH = 800f, StageUnits = 9.44f;
        internal const int OrderFigure = 100, OrderFront = 200;      // the layers of a scene sit at 10 to 21

        private struct Step {
            public float X, Y, Height, Rot, Sx, Sy, Alpha, R, G, B;
            public bool Flip, Set;
        }

        private static Step[] track;
        private static GameObject holder;
        private static PoolablePlayer figure;
        private static SpriteRenderer[] parts;
        private static SpriteRenderer body;
        private static Sprite still;                 // the prefab's standing picture, the only one without a ground shadow in it
        private static float unitHeight;             // body height at scale 1, in units of the scene root
        private static Vector2 foot;                 // foot point at scale 1, relative to the figure's root
        private static int partsAt;
        private static bool skinPosed;
        private static int settleTicks;
        private static bool warned;

        /// <summary>Has this scene a track, so that the real figure stands in for the drawn victim?</summary>
        internal static bool Active => track != null;

        private static void Warn(string text) {
            if (warned) return;
            warned = true;
            HalloweenPlugin.Logger?.LogWarning($"[Halloween] kill figure: {text}");
        }

        internal static void Begin(string res, int frames, Transform root, int layer, int victimColor) {
            End();
            try {
                if (!HalloweenAssets.Exists(res)) return;
                track = Parse(HalloweenAssets.Read(res), frames);
                if (track == null) { Warn("track not readable: " + res); return; }
                Create(root, layer, victimColor);
            } catch (Exception e) { Warn(e.Message); }
        }

        private static Step[] Parse(byte[] data, int frames) {
            if (data == null || frames < 1) return null;
            var steps = new Step[frames];
            bool any = false;
            foreach (var raw in Encoding.UTF8.GetString(data).Split('\n')) {
                var line = raw.Trim().TrimStart('\uFEFF');
                if (line.Length == 0 || line[0] == '#') continue;
                var p = line.Split((char[])null, StringSplitOptions.RemoveEmptyEntries);
                if (p.Length < 13) continue;
                var v = new float[13];
                bool ok = true;
                for (int i = 0; i < 13; i++) ok &= float.TryParse(p[i], NumberStyles.Float, CultureInfo.InvariantCulture, out v[i]) && !float.IsNaN(v[i]) && !float.IsInfinity(v[i]);
                int at = (int)v[0] - 1;
                if (!ok || at < 0 || at >= frames) continue;
                steps[at] = new Step { X = v[1], Y = v[2], Height = v[3], Rot = v[4], Sx = v[5], Sy = v[6], Flip = v[7] > 0.5f, Alpha = v[8],
                                       R = v[9], G = v[10], B = v[11], Set = true };
                any = true;
            }
            return any ? steps : null;
        }

        private static PoolablePlayer Prefab() {
            try {
                var hud = HudManager.Instance;
                if (hud.Alive() && hud.IntroPrefab != null && hud.IntroPrefab.PlayerPrefab != null) return hud.IntroPrefab.PlayerPrefab;
            } catch { }
            return null;
        }

        private static void Create(Transform root, int layer, int victimColor) {
            var prefab = Prefab();
            if (prefab == null) { Warn("no figure prefab"); return; }
            holder = new GameObject("KillFigure") { layer = layer };
            holder.transform.SetParent(root, false);
            figure = UnityEngine.Object.Instantiate(prefab, holder.transform);
            figure.transform.localPosition = Vector3.zero;
            figure.transform.localRotation = Quaternion.identity;
            figure.transform.localScale = Vector3.one;

            var outfit = new NetworkedPlayerInfo.PlayerOutfit { ColorId = victimColor, HatId = "", SkinId = "", VisorId = "", PlayerName = "" };
            try {
                var own = PlayerControl.LocalPlayer.Data.DefaultOutfit;      // a victim only ever sees his own scene
                outfit.HatId = own.HatId; outfit.SkinId = own.SkinId; outfit.VisorId = own.VisorId;
            } catch { }
            outfit.PetId = "pet_EmptyPet";
            // MaskType.None: the player material obeys sprite masks, an open chat window cut a rectangle out of the victim once
            figure.UpdateFromPlayerOutfit(outfit, PlayerMaterial.MaskType.None, false, false);
            try {
                var cos = figure.cosmetics;
                if (cos.nameText != null) cos.nameText.gameObject.SetActive(false);
                if (cos.colorBlindText != null) cos.colorBlindText.gameObject.SetActive(false);
            } catch { }
            foreach (var t in holder.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = layer;

            body = figure.cosmetics.currentBodySprite.BodySprite;
            still = body.sprite;
            var b = body.bounds;
            float s = Mathf.Max(0.0001f, Mathf.Abs(root.lossyScale.y));
            unitHeight = Mathf.Max(0.05f, b.size.y / s);
            var at = holder.transform.position;
            foot = new Vector2((b.center.x - at.x) / s, (b.min.y - at.y) / s);
#if FIGURTEST
            HalloweenPlugin.Logger?.LogInfo($"[Halloween] kill figure: body {unitHeight:F2} units, foot {foot.x:F2} / {foot.y:F2}.");
#endif
            Collect();
        }

        // the skin and a downloaded hat arrive a little later, so the parts are collected again during the first second
        private static void Collect() {
            parts = holder.GetComponentsInChildren<SpriteRenderer>(true);
            foreach (var sr in parts) {
                if (sr == null) continue;
                if (sr.sortingOrder < OrderFigure - 20) sr.sortingOrder = OrderFigure + Mathf.Clamp(sr.sortingOrder, -20, 60);
            }
        }

        // One still picture for the whole scene. The game's run clip fits neither the hat nor the skin of this figure and brings
        // an opaque ground shadow of its own, its idle clip has that shadow too; the scene draws the shadow itself.
        // The skin loads asynchronously and first shows a picture without its shoes, so it is set to its idle picture at once.
        private static void Pose() {
            if (body.Alive() && still != null && body.sprite != still) body.sprite = still;
            if (skinPosed) return;
            try {
                var view = figure.GetSkinView();
                var anim = figure.GetSkinSpriteAnim();
                if (view == null || anim == null || view.IdleAnim == null) return;
                anim.Play(view.IdleAnim, 1f);
                var animator = anim.GetComponent<Animator>();
                if (animator != null) animator.Update(0f);
                skinPosed = true;
            } catch (Exception e) { skinPosed = true; Warn("skin: " + e.Message); }
        }

        internal static void Show(int frame) {
            if (track == null || !holder.Alive() || figure == null || frame < 0 || frame >= track.Length) return;
            try {
                var s = track[frame];
                bool visible = s.Set && s.Alpha > 0.004f;
                if (holder.activeSelf != visible) holder.SetActive(visible);
                if (!visible) return;
                if (frame - partsAt >= 4 && frame <= 28) { partsAt = frame; Collect(); }

                float u = StageUnits / StageW, k = s.Height * u / unitHeight;
                holder.transform.localPosition = new Vector3((s.X - StageW * 0.5f) * u, (StageH * 0.5f - s.Y) * u, 0f);
                holder.transform.localRotation = Quaternion.Euler(0f, 0f, s.Rot);
                holder.transform.localScale = new Vector3(s.Sx, s.Sy, 1f);
                figure.transform.localScale = new Vector3(k, k, 1f);
                figure.transform.localPosition = new Vector3((s.Flip ? foot.x : -foot.x) * k, -foot.y * k, 0f);
                figure.SetFlipX(s.Flip);
                Pose();
                var tint = new Color(s.R, s.G, s.B, s.Alpha);
                foreach (var sr in parts) if (sr.Alive()) sr.SetTint(tint);
            } catch (Exception e) { Warn(e.Message); }
        }

        /// <summary>Called every game frame before the scene starts: true once the skin shows its idle picture, which takes a frame after
        /// it was set. No figure or no skin: true at once.</summary>
        internal static bool Settled() {
            if (track == null || !holder.Alive() || figure == null || !holder.activeSelf) return true;
            Pose();
            return skinPosed && ++settleTicks >= 2;
        }

        internal static void End() {
            track = null;
            parts = null;
            figure = null;
            body = null;
            still = null;
            partsAt = 0;
            skinPosed = false;
            settleTicks = 0;
            try { if (holder != null) UnityEngine.Object.Destroy(holder); } catch { }
            holder = null;
        }
    }
}
