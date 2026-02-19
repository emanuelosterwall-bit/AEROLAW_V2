import { useMemo } from "react";
import type { GapItem as GapItemType } from "../../types/analysis";
import GapItem from "./GapItem";

interface GapAnalysisReportProps {
  gaps: GapItemType[];
  summary: string | null;
}

function groupByChapter(gaps: GapItemType[]) {
  const grouped: Record<string, GapItemType[]> = {};
  const ungrouped: GapItemType[] = [];

  for (const gap of gaps) {
    if (gap.chapter_group) {
      if (!grouped[gap.chapter_group]) {
        grouped[gap.chapter_group] = [];
      }
      grouped[gap.chapter_group].push(gap);
    } else {
      ungrouped.push(gap);
    }
  }

  return { grouped, ungrouped };
}

export default function GapAnalysisReport({
  gaps,
  summary,
}: GapAnalysisReportProps) {
  const nonCompliant = gaps.filter((g) => g.status === "non_compliant").length;
  const partial = gaps.filter((g) => g.status === "partially_compliant").length;
  const compliant = gaps.filter((g) => g.status === "compliant").length;

  const { grouped, ungrouped } = useMemo(() => groupByChapter(gaps), [gaps]);
  const hasChapterGroups = Object.keys(grouped).length > 0;

  return (
    <div>
      {summary && (
        <div className="mb-6 p-4 bg-white rounded-lg border border-navy-100">
          <h3 className="text-sm font-semibold text-navy-800 mb-2">
            Executive Summary
          </h3>
          <p className="text-sm text-navy-600 whitespace-pre-line">{summary}</p>
        </div>
      )}

      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="p-3 bg-red-50 rounded-lg text-center">
          <p className="text-2xl font-bold text-red-700">{nonCompliant}</p>
          <p className="text-xs text-red-600">Non-Compliant</p>
        </div>
        <div className="p-3 bg-amber-50 rounded-lg text-center">
          <p className="text-2xl font-bold text-amber-700">{partial}</p>
          <p className="text-xs text-amber-600">Partially Compliant</p>
        </div>
        <div className="p-3 bg-emerald-50 rounded-lg text-center">
          <p className="text-2xl font-bold text-emerald-700">{compliant}</p>
          <p className="text-xs text-emerald-600">Compliant</p>
        </div>
      </div>

      {hasChapterGroups ? (
        <div className="space-y-6">
          {Object.entries(grouped).map(([chapter, chapterGaps]) => (
            <div key={chapter}>
              <h4 className="text-sm font-semibold text-navy-700 mb-3 pb-2 border-b border-navy-100">
                {chapter}
                <span className="ml-2 text-xs font-normal text-navy-400">
                  ({chapterGaps.length} finding{chapterGaps.length !== 1 ? "s" : ""})
                </span>
              </h4>
              <div className="space-y-3">
                {chapterGaps.map((gap) => (
                  <GapItem key={gap.id} gap={gap} />
                ))}
              </div>
            </div>
          ))}
          {ungrouped.length > 0 && (
            <div>
              <h4 className="text-sm font-semibold text-navy-700 mb-3 pb-2 border-b border-navy-100">
                Other Findings
                <span className="ml-2 text-xs font-normal text-navy-400">
                  ({ungrouped.length} finding{ungrouped.length !== 1 ? "s" : ""})
                </span>
              </h4>
              <div className="space-y-3">
                {ungrouped.map((gap) => (
                  <GapItem key={gap.id} gap={gap} />
                ))}
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="space-y-3">
          {gaps.map((gap) => (
            <GapItem key={gap.id} gap={gap} />
          ))}
        </div>
      )}
    </div>
  );
}
