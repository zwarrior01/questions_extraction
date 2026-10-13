"""What each UM rule tests: the knowledge a student must SUPPLY (T) and its main misconception (M).

Written once per rule from the rule's skill, before any check was run, without looking at check outputs. This is the
'must withhold' part of a construct card. M is the rulebook's misconception field (rules/physics_rules.json), reworded
as a belief a student holds.
"""
CONSTRUCT = {
    "PHY-UM-01": ("Which physical quantities are the SI base quantities, and the difference between a quantity and its unit.",
                  "A unit name such as metre or kilogram can stand for a base quantity, and any familiar quantity may be a base quantity."),
    "PHY-UM-02": ("The dimensional formula of each quantity involved, which the student must work out from its definition.",
                  "Quantities with related names (such as heat capacity and specific heat) have the same dimensions."),
    "PHY-UM-03": ("How to convert a value between unit systems: the numerical value scales with the ratio of the old to the new unit sizes raised to the quantity's dimensional powers.",
                  "To convert, multiply by the ratio of the unit sizes once, ignoring the powers of each dimension."),
    "PHY-UM-05": ("The rules of significant figures: which digits and zeros are significant, and how many significant figures or decimal places a computed result keeps.",
                  "All zeros are significant, and a result keeps as many digits as the calculator shows or as the most precise value."),
    "PHY-UM-06": ("The rule for rounding a result to the allowed precision, including which rule applies to sums versus products and the rounding convention.",
                  "Round sums and products the same way, by significant figures, and always round a 5 upward."),
    "PHY-UM-09": ("That the absolute uncertainties of measured quantities add when the quantities are added OR subtracted.",
                  "When two measured quantities are subtracted, their uncertainties are subtracted too."),
    "PHY-UM-10": ("That the relative (fractional or percentage) uncertainties add when measured quantities are multiplied or divided.",
                  "For a product or quotient, the absolute uncertainties are added."),
    "PHY-UM-11": ("That in a power law each relative uncertainty is multiplied by the magnitude of its exponent before adding.",
                  "Relative uncertainties are added without multiplying by the exponents."),
    "PHY-UM-12": ("How to find the order of magnitude of a value, including the convention for rounding the leading factor.",
                  "The order of magnitude is just the exponent of ten as written, whatever the leading factor."),
    "PHY-UM-13": ("The dimensions of each quantity, worked out from its defining relation.",
                  "Powers of length and time can be read off the unit name without using the defining relation."),
    "PHY-UM-14": ("That terms added or subtracted in a physical equation must have the same dimensions, so each constant takes the dimensions that make its term match.",
                  "Only one term (or one side) of an equation needs to be dimensionally checked."),
    "PHY-UM-15": ("That the argument of an exponential, logarithm or trigonometric function must be dimensionless.",
                  "An exponential or sine can take an argument that has dimensions."),
    "PHY-UM-16": ("The method of equating the powers of each base dimension on both sides to find unknown exponents, and the dimensions of the quantities involved.",
                  "Dimensional analysis also fixes numerical constants, and exponents can be guessed from familiar formulae."),
    "PHY-UM-18": ("How a quantity's numerical value changes when the base units are changed: scale by each unit ratio raised to the dimensional exponent, in the inverse direction to the unit size.",
                  "If the unit becomes larger, the numerical value becomes larger too."),
    "PHY-UM-19": ("What dimensional analysis cannot determine: dimensionless constants, relations involving sums of terms, and which of two quantities with the same dimensions is meant.",
                  "A dimensionally correct formula is necessarily physically correct and complete."),
}
