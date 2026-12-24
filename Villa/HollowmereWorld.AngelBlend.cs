// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
//
// HollowmereWorld.AngelBlend - drawn in-between pictures for the pose changes of the Weeping Angels (User 24.12.).
//
// Only the picture changes: AngelSlot.Pose, the kill rule, the collider and the network code know nothing about it. The poses
// form one chain, "hands before the eyes - rt1 - rt2 - turn - ts1 - ts2 - step", and a statue walks along it picture by picture
// to its new pose. A new pose during the walk just changes the direction from where the statue is. The pictures are shown on
// the statue's own renderer, so a statue that jumps on the way takes them along.
// The pictures are loose files (Resources/villa/villa_angel_a<n>_<rt1|rt2|ts1|ts2>.png, 352 x 400, same base as the statue in
// the atlas). Without them, with another texture version (F9) or with an unexpected atlas the statue switches at once as before.

using System;
using System.Collections.Generic;
using UnityEngine;

namespace UnknownsHalloween;

using UnknownsHalloween.Fast; // Time, Mathf, Vector2 ... of UnityMath.cs / UnityFast.cs win over UnityEngine

internal sealed partial class HollowmereWorld
{
    private static readonly string[] AngelChain = { null, "rt1", "rt2", "turn", "ts1", "ts2", "step" };
    private const float AngelBlendNear = 0.08f;    // seconds per picture for a neighbouring pose (0.16 s in all)
    private const float AngelBlendFar = 0.04f;     // the direct way between "hands before the eyes" and "step" (0.2 s in all)
    private const int AngelBlendW = 352, AngelBlendH = 400;
    private static readonly Dictionary<string, Texture2D> _blendTex = new();
    private static readonly List<Sprite> _blendSprites = new();

    private static int ChainIndex(string pose) => pose == "step" ? 6 : pose == "turn" ? 3 : 0;

    /// <summary>After AngelReset (variants are known): hang the in-between pictures onto the statues.</summary>
    private void AngelBlendReset()
    {
        AngelBlendDestroy();
        int ready = 0;
        foreach (var s in _slots)
        {
            s.Blend = false;
            s.ChainAt = ChainIndex(s.Pose);
            s.ChainNext = 0f;
            try
            {
                s.Blend = s.Props.Count > 0 && s.Props.TrueForAll(pv => AngelBlendLoad(pv, s));
                if (s.Blend) ready++;
            }
            catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"{LogPrefix} angel in-between pictures a{s.Variant}: {e.Message}"); }
        }
        if (ready > 0) HalloweenPlugin.Logger.LogInfo($"{LogPrefix} weeping angels: {ready} with drawn pose changes");
    }

    private static bool AngelBlendLoad(PropVar pv, AngelSlot s)
    {
        if (!pv.Orig.Alive() || !pv.Vars.ContainsKey("turn") || !pv.Vars.ContainsKey("step")) return false;
        // where the 352 x 400 picture sits in the statue's atlas rectangle, from the lower left corner
        var size = pv.Orig.rect;
        int w = Mathf.RoundToInt(size.width), h = Mathf.RoundToInt(size.height);
        int x, y;
        if (w == 352 && h == 681) { x = 0; y = 89; }            // churchyard
        else if (w == 400 && h == 920) { x = 24; y = 316; }     // fountain
        else return false;
        var made = new List<(string Key, Sprite Sprite)>();
        foreach (var key in AngelChain)
        {
            if (key == null || key == "turn" || key == "step") continue;
            var tex = AngelBlendTexture($"UnknownsHalloween.Resources.villa_angel_a{s.Variant}_{key}.png");
            if (tex == null) return false;
            // same anchor and scale as the picture it stands in for
            var like = pv.Vars["turn"];
            var pivot = new UnityEngine.Vector2((like.pivot.x - x) / AngelBlendW, (like.pivot.y - y) / AngelBlendH);
            var sp = Sprite.Create(tex, new Rect(0, 0, AngelBlendW, AngelBlendH), pivot, like.pixelsPerUnit, 0, SpriteMeshType.FullRect);
            sp.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
            _blendSprites.Add(sp);
            made.Add((key, sp));
        }
        foreach (var (key, sp) in made) pv.Vars[key] = sp;
        return true;
    }

    /// <summary>One texture per picture, shared by all statues of a variant; null without the file.</summary>
    private static Texture2D AngelBlendTexture(string res)
    {
        if (_blendTex.TryGetValue(res, out var have) && have.Alive()) return have;
        if (!HalloweenAssets.Exists(res)) return null;
        var data = HalloweenAssets.Read(res);
        if (data == null) return null;
        var tex = new Texture2D(2, 2, TextureFormat.RGBA32, false);
        if (!ImageConversion.LoadImage(tex, data, true) || tex.width != AngelBlendW || tex.height != AngelBlendH)
        {
            UnityEngine.Object.Destroy(tex);
            return null;
        }
        tex.wrapMode = TextureWrapMode.Clamp;
        tex.hideFlags |= HideFlags.HideAndDontSave | HideFlags.DontUnloadUnusedAsset;
        _blendTex[res] = tex;
        return tex;
    }

    /// <summary>The map is gone or gets rebuilt: free sprites and textures (0.6 MB each).</summary>
    private static void AngelBlendDestroy()
    {
        foreach (var sp in _blendSprites) if (sp.Alive()) UnityEngine.Object.Destroy(sp);
        _blendSprites.Clear();
        foreach (var tex in _blendTex.Values) if (tex.Alive()) UnityEngine.Object.Destroy(tex);
        _blendTex.Clear();
    }

    private static bool AngelBlendAllowed(AngelSlot s) =>
        s.Blend && (!TextureVersions.Enabled || TextureVersions.ChosenId(HollowmereMap.Key) == "installed");

    /// <summary>Called by SetPose once s.Pose is set: walk to the new pose, or show it at once without in-between pictures.</summary>
    private static void AngelBlendStart(AngelSlot s)
    {
        int to = ChainIndex(s.Pose);
        if (!AngelBlendAllowed(s))
        {
            s.ChainAt = to;
            foreach (var pv in s.Props) Show(pv, s.Pose);
            return;
        }
        s.ChainSecs = Math.Abs(to - s.ChainAt) > 3 ? AngelBlendFar : AngelBlendNear;
        float now = Time.time;
        if (s.ChainNext < now) s.ChainNext = now;       // standing still: the first picture comes at once, otherwise in the running beat
        AngelBlendStep(s, now);
    }

    /// <summary>Every frame (Tick).</summary>
    private void AngelBlendTick()
    {
        float now = Time.time;
        foreach (var s in _slots) if (s.Blend) AngelBlendStep(s, now);
    }

    private static void AngelBlendStep(AngelSlot s, float now)
    {
        int to = ChainIndex(s.Pose), at = s.ChainAt;
        while (s.ChainAt != to && now >= s.ChainNext)
        {
            s.ChainAt += to > s.ChainAt ? 1 : -1;
            s.ChainNext += s.ChainSecs;
        }
        if (s.ChainAt == at) return;
        foreach (var pv in s.Props) Show(pv, AngelChain[s.ChainAt]);
    }
}
