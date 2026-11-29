import SairAC.Divisibility
import Mathlib.Algebra.Group.TypeTags.Basic

/-! # Substitution and basis changes in the free group on `x, y` -/

namespace SairAC

def substitute (u v : Word) : Word →* Word := FreeGroup.lift (pair u v)

@[simp] theorem substitute_x (u v : Word) : substitute u v x = u := by
  simp [substitute, x]

@[simp] theorem substitute_y (u v : Word) : substitute u v y = v := by
  simp [substitute, y]

theorem wordHom_ext {G : Type*} [Monoid G] {f g : Word →* G}
    (hx : f x = g x) (hy : f y = g y) : f = g := by
  apply FreeGroup.ext_hom
  rw [Fin.forall_fin_two]
  exact ⟨hx, hy⟩

/-- Evaluate a word by giving `x` and `y` integer weights. -/
def exponentSum (a b : ℤ) : Word →* Multiplicative ℤ :=
  FreeGroup.lift (fun i : Fin 2 => if i = 0 then Multiplicative.ofAdd a else Multiplicative.ofAdd b)

@[simp] theorem exponentSum_x (a b : ℤ) : exponentSum a b x = Multiplicative.ofAdd a := by
  simp [exponentSum, x]

@[simp] theorem exponentSum_y (a b : ℤ) : exponentSum a b y = Multiplicative.ofAdd b := by
  simp [exponentSum, y]

/-- Construct a free-group automorphism by checking its inverse on both generators. -/
def basisChange (f g : Word →* Word)
    (hx : g (f x) = x) (hy : g (f y) = y) (hx' : f (g x) = x) (hy' : f (g y) = y) :
    Word ≃* Word where
  toFun := f
  invFun := g
  left_inv w := DFunLike.congr_fun (wordHom_ext (f := g.comp f) (g := MonoidHom.id _) hx hy) w
  right_inv w := DFunLike.congr_fun (wordHom_ext (f := f.comp g) (g := MonoidHom.id _) hx' hy') w
  map_mul' := f.map_mul

@[simp] theorem basisChange_hom (f g : Word →* Word) (hx hy hx' hy') :
    (basisChange f g hx hy hx' hy').toMonoidHom = f := rfl

def swapXY : Word ≃* Word :=
  basisChange (substitute y x) (substitute y x) (by simp) (by simp) (by simp) (by simp)

@[simp] theorem swapXY_x : swapXY x = y := substitute_x y x
@[simp] theorem swapXY_y : swapXY y = x := substitute_y y x

theorem swapXY_involutive : Function.Involutive swapXY := fun w =>
  DFunLike.congr_fun (wordHom_ext (f := swapXY.toMonoidHom.comp swapXY.toMonoidHom)
    (g := MonoidHom.id _) (by simp) (by simp)) w

def invertX : Word ≃* Word :=
  basisChange (substitute x⁻¹ y) (substitute x⁻¹ y) (by simp) (by simp) (by simp) (by simp)

@[simp] theorem invertX_x : invertX x = x⁻¹ := substitute_x x⁻¹ y
@[simp] theorem invertX_y : invertX y = y := substitute_y x⁻¹ y

def invertBoth : Word ≃* Word :=
  basisChange (substitute x⁻¹ y⁻¹) (substitute x⁻¹ y⁻¹) (by simp) (by simp) (by simp) (by simp)

@[simp] theorem invertBoth_x : invertBoth x = x⁻¹ := substitute_x x⁻¹ y⁻¹
@[simp] theorem invertBoth_y : invertBoth y = y⁻¹ := substitute_y x⁻¹ y⁻¹

def invertYBasis : Word ≃* Word :=
  basisChange invertY invertY (by simp) (by simp) (by simp) (by simp)

@[simp] theorem invertYBasis_hom : invertYBasis.toMonoidHom = invertY := rfl

@[simp] theorem invertYBasis_x : invertYBasis x = x := invertY_x
@[simp] theorem invertYBasis_y : invertYBasis y = y⁻¹ := invertY_y

end SairAC
