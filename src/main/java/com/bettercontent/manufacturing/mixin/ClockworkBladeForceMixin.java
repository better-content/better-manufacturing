package com.bettercontent.manufacturing.mixin;

import com.bettercontent.manufacturing.integration.clockwork.ClockworkBladeRating;
import com.llamalad7.mixinextras.sugar.Local;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.Slice;
import org.valkyrienskies.clockwork.content.contraptions.propeller.blades.BladeData;

/** Only the blade section's integration weight changes, not its sampled position or pitch. */
@Mixin(targets = "org.valkyrienskies.clockwork.content.forces.PropellerAerodynamics", remap = false)
public abstract class ClockworkBladeForceMixin {
    // Clockwork also creates elements for non-blade surfaces before the blade loop.
    @ModifyArg(method = "prepare", index = 3, require = 1, allow = 1,
        slice = @Slice(from = @At(value = "INVOKE", target =
            "Lorg/valkyrienskies/clockwork/content/contraptions/propeller/blades/BladeData;getWide()Z")),
        at = @At(value = "INVOKE", target =
            "Lorg/valkyrienskies/clockwork/content/forces/PropellerAerodynamics$Element;<init>" +
            "(Lorg/joml/Vector3d;Lorg/joml/Vector3d;Lorg/joml/Vector3d;DDDZILkotlin/jvm/internal/DefaultConstructorMarker;)V"))
    private double manufacturing$bladeLiftArea(double spanLength, @Local BladeData blade) {
        Object data = blade;
        return spanLength * (data instanceof ClockworkBladeRating rated ? rated.manufacturing$bladeResponse() : 1);
    }
}
