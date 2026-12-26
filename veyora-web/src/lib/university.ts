// Domain heuristic only. It does not prove that someone is a student.
const PATTERNS = [
  /(^|\.)edu$/, // United States and others: mit.edu
  /\.edu\.[a-z]{2}$/, // .edu.au, .edu.lk, .edu.sg, ...
  /\.ac\.[a-z]{2}$/, // .ac.uk, .ac.jp, .ac.lk, .ac.nz, .ac.in, ...
  // Countries without an academic suffix: common university naming.
  /(^|\.)(uni|tu|fh|hs|th|lmu|tum|fu|hu|rwth|kit|stud|student)([.-][\w-]+)*\.de$/,
  /(^|\.)(utoronto|mail\.utoronto|ubc|mcgill|uwaterloo|ualberta|uottawa|umontreal|yorku|queensu|uwo|sfu|ucalgary|mcmaster|dal|concordia)\.ca$/,
  /(^|\.)(univ-[\w-]+|sorbonne-universite|polytechnique)\.(fr|edu)$/,
  /(^|\.)(ethz|epfl|uzh|unibe|unibas|unige|unil)\.ch$/,
  /(^|\.)(uva|tudelft|uu|rug|tue|utwente|leidenuniv|maastrichtuniversity|wur|vu)\.nl$/,
  /(^|\.)(uni[\w-]+|polimi|polito)\.it$/,
];

export function isUniversityEmail(email: string): boolean {
  const domain = email.trim().toLowerCase().split("@")[1];
  return !!domain && PATTERNS.some((p) => p.test(domain));
}
