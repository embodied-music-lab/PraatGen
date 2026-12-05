# EML Stats & Graphs — Procedure Index

Generated: 5 December 2026 | Built by `tools/build_procedure_registry.py`

# Part of EML PraatGen GPL-3.0-or-later — Ian Howell, Embodied Music Lab

Read this file in full. It names every procedure in the EML library,
grouped as `EML_PROCEDURE_REGISTRY.md` groups them, and holds names only.

- For a procedure's purpose, parameters and source file, search
  `EML_PROCEDURE_REGISTRY.md` for its exact name. Never read the registry in
  full.
- The registry's Parameters column lists inputs only. Take a return variable
  from the `Outputs:` line of the procedure's own header, which the linter's
  `--procedure` extract prints.
- Get a procedure's source from the linter's `--procedure` extract, and copy
  it into the script. Generated code never uses `include`
  (`RULES_RETRIEVAL.md`, Retrieval Protocol step 12).
- A name that starts `eml_` is a helper outside the Stats & Graphs plugin's
  scripting interface, and the registry's Scope column calls it internal.
  That distinction belongs to the plugin. Copy any procedure listed here,
  of either kind.

## Stats: Descriptive (23)
eml_hasUndefined, emlMean, emlMedian, emlMode, emlPercentile, emlQuartiles, emlVariance, emlSD, emlSEM, eml_pairwiseSum, emlSkewness, emlKurtosis, emlGeometricMean, emlHarmonicMean, emlTrimmedMean, emlWinsorizedMean, emlMAD, emlRange, emlCI, emlDescribe, eml_swPoly, emlShapiroWilk, emlGaussianLogLik

## Stats: Utilities (36)
eml_sortPairsByValue, emlRankVector, emlCountIf, emlSubset, emlUniqueValues, emlFrequency, emlCumulativeSum, emlDiff, emlLag, emlBinData, emlZScore, emlRemoveUndefined, emlSortWithIndex, emlConcatenateVectors, emlRepeatVector, emlFileStamp, emlGenerateUniquePath, emlObjMark, eml_reap, eml_selStr, eml_vecStr, eml_reselect, emlScopeClose, emlScopeCloseKeepSel, emlScopeCloseKeepVec, emlKeepOnly, emlCommaListToVector, emlProposeName, emlInfoRule, emlInfoSection, emlInfoLine, emlInfoBar, emlSetSpeakerDefaults, emlIsVowelPhoneme, emlDrawDemoButton, emlDrawWaveformInDemo

## Stats: Extraction (59)
emlExtractColumn, emlExtractColumnAsStrings, emlExtractGroupVectors, emlExtractPairedColumns, emlExtractPitchValues, emlExtractFormantValues, emlExtractIntensityFrames, emlExtractHarmonicityFrames, emlValidateTable, eml_normalizeLabel, eml_strictNumericColumn, eml_classifyCell, eml_openColumn, eml_readCell, eml_strictOneCell, eml_auditNote, eml_level2Refusal, eml_emptyCellDisclosure, eml_joinDisclosureClauses, eml_appendWarning, emlAuditColumn, emlValidateNumericColumn, emlTableColumnNames, emlColumnIndex, emlKeepChoice, emlCountGroups, eml_groupSubset, eml_getGroupData, eml_getGroupPairedData, eml_twoWayCompleteCase, emlColumnRoleKeywordDefaults, eml_kwScan, emlGuessColumnRoles, emlCheckDataScheme, emlCheckSourceFile, eml_isMissingToken, emlRepairClassify, emlCommaColumnMode, eml_cleanVerdict, eml_repairNote, emlRunCleanData, emlStripHeaderQuotes, eml_fpMix, eml_fpCompose, emlDataFingerprint, emlGroupFingerprint, emlAnalysisFingerprint, emlFingerprintsAgree, emlStoreKeyTake, emlPublishAbsentMatrix, emlPublishAnalysisResult, emlStoreIdentityAgrees, emlReadLtasBins, emlBuildFrameTable, emlToTable, emlVectorsToTable, emlReshapeSeriesLong, emlReshapeSeriesWide, emlCleanConvertedTable

## Stats: Output (89)
emlResetExplanations, emlEmitMode, emlEmit, emlExplainLine, emlPadRight, emlUnderscoreToSpace, emlClearInfo, emlReportContext, emlReportHeader, emlReportFooter, emlReportSection, eml_fixed, eml_sig3, emlReportLine, emlReportLineString, emlReportGroupOrderLine, emlGroupOrderName, emlReportBlank, emlReportPWithExact, emlRenderResultSettings, emlSettingsChangeNote, emlSettingsVocabulary, emlFormatP, emlFormatCI, emlCILevelLabel, emlFormatTestResult, emlFormatEffectLabel, emlReportDescriptiveHeader, emlReportDescriptiveRow, emlReportAPA, emlAsciiFold, emlReportToFile, emlSaveInfoToFile, emlCSVInit, emlCSVInitRows, emlCSVMark, emlCSVRewind, emlCSVTermType, emlCSVSetTable, eml_csvQuote, emlCSVAdd, emlCSVAddStr, eml_csvAppend, emlCSVAddDescriptives, emlExportStatsCSV, emlHaveExportableResult, emlExportResultFiles, emlWrapperCommonFields, emlHandleCommonFields, eml_auditLabelColumn, eml_defaultRowLabels, eml_nameUnlabelledColumns, eml_auditTorRowLabels, eml_auditTorColumnLabels, eml_dropStaleConverted, emlWrapperInit, eml_saveSafeBaseName, eml_saveFolderWritable, eml_saveReceiptLines, eml_saveFileLanded, eml_saveAddFormat, eml_saveMergeFormats, eml_saveFigureFormats, eml_saveFormatRedirectLines, emlSavePanel, emlWizardExplainP, emlWizardExplainEffectD, emlWizardExplainEffectG, emlWizardExplainEffectR, emlWizardExplainEffectEta2, emlWizardExplainEffectPartialEta2, emlWizardExplainEffectEpsilon2, emlCohenMagnitudeEta2, emlWizardExplainCorrelation, emlWizardExplainR2, emlWizardExplainT, emlWizardExplainF, emlWizardExplainDfBetween, emlWizardExplainDfWithin, emlWizardExplainDfTTest, emlWizardExplainDfPaired, emlWizardExplainDfCorrelation, emlWizardExplainNormW, emlWizardExplainSkewness, emlWizardExplainKurtosis, emlWrapText, emlReportNote, emlErrorDialog, emlReportDescriptiveAnalysis

## Stats: Studentized Range (7)
eml_srqRangeComplement, eml_srqWprobComplement, eml_srqOuterPanel16, eml_srqPanelOneGeometric, emlSrqFwdCacheInit, emlStudentizedRangeQ, emlInvStudentizedRangeQ

## Stats: Two-Way ANOVA Kernel (12)
emlAnovaKernelTwoWay, eml_ak2_gather, eml_ak2_designSubset, eml_ak2_ols, eml_ak2_buildContrast, eml_ak2_buildL, eml_ak2_typeIIIeffect, emlLeveneTest, emlAnovaKernelTwoWayEMM, eml_ak2_buildLSlice, emlAnovaKernelTwoWaySimpleEffects, emlAnovaKernelTwoWayPostHoc

## Stats: Wilcoxon Intervals (4)
eml_wciW2, eml_wciWPaired, eml_wciZeroin, emlWilcoxonIntervalApprox

## Stats: Inferential (44)
emlTTest, emlTTestPaired, emlCohenD, emlTTestInterval, eml_pearsonCore, emlPearsonCorrelation, emlPearsonFisherInterval, emlSpearmanCorrelation, eml_prho, eml_spearmanExactEligible, eml_spearmanPspearman, emlSpearmanExactP, emlSpearmanCorrelationDispatch, eml_mannWhitneyExactP, emlMannWhitneyU, emlHodgesLehmannTwoSample, eml_wilcoxonExactP, emlCohenDz, emlWilcoxonSignedRank, emlHodgesLehmannPaired, emlRankBiserialR, emlMatchedPairsR, emlBonferroni, emlHolm, emlBenjaminiHochberg, emlTableFromGroups, eml_tukeyPairwiseFromGroups, emlOneWayAnova, emlRequireColumnPresent, emlRequireNumericColumn, emlTwoWayAnova, emlEpsilonSquared, emlKruskalWallis, emlDunnTest, emlPairwiseT, emlPairwiseWilcoxon, emlScheffe, emlScheffeInterval, emlBrownForsythe, emlWelchAnova, emlGamesHowell, emlLinearRegression, emlTheilSen, emlOLSInfluence

## Stats: Psychometrics (3)
eml_listwiseComplete, emlCronbachAlpha, emlAlphaInfluence

## Stats: Categorical (2)
emlChiSquareIndependence, emlWilsonInterval

## Stats: Result Writer (22)
eml_vocabHas, eml_vocabCheck, emlResultBegin, eml_colIndex, emlTidyRow, emlTidyNum, emlTidyStr, emlGlanceNum, emlGlanceStr, emlAugmentFrom, emlAugmentNum, eml_rwQuote, eml_orderedCols, emlResultClearAll, emlTidyClear, eml_renderTidy, eml_writeTidyFile, eml_ensureExtraSlots, emlResultClearExtras, emlResultStageExtra, emlResultWriteTidy, emlResultWrite

## Stats: Script Recorder (60)
emlRecordInit, emlRecordMetaGet, emlRecordMetaSet, emlRecordSweepOrphans, emlRecordOrphanCheck, emlPluginFolder, emlPluginRoot, emlRecordBegin, emlRecordDiscard, emlRecordHeader, emlRecordSource, emlRecordAnalysisStep, emlRecordDrawStep, emlRecordConvert, emlRecordCleanData, emlRecordCreateStep, emlRecordFilePath, emlRecordOriginKnown, emlRecordPrecondition, emlRecordOriginCapture, emlRecordOrigin, emlRecordStampDate, emlRecordReadStep, emlRecordCaptureEnv, emlRecordCapturePage, emlRecordCaptureSeriesPens, emlRecordCaptureStats, emlRecordCaptureAnnotations, emlRecordNewRun, emlRecordClaimRun, emlRecordStep, emlRecordMark, emlRecordRewind, emlRecordResult, emlRecordHasColumn, emlRecordAxisRequest, emlRecordAxisNote, emlRecordAxisFixed, emlRecordLoadPhrases, emlPhrase, emlRecordCommentBlock, emlRecordColumnSpec, emlRecordPageSpec, emlRecordPageGloss, emlRecordColumnGloss, emlRecordSplitArgs, emlRecordQuotedLiteral, emlRecordQuotedVectorLiteral, emlRecordRunOf, emlRecordRunSuffix, emlRecordColumnManifest, emlRecordAxisGloss, emlRecordTableManifest, emlRecordRender, emlRecordFlush, emlRecordMakeFolder, emlRecordStripStamp, emlRecordReplaySave, emlRecordReplayRead, emlRecordReplayName

## Stats: Shared Reporters (15)
emlCIAlphaInForce, emlReportTwoGroupComparison, emlReportAnovaComparison, emlReportKWComparison, emlReportCorrelationAnalysis, emlReportRegressionTheilSen, emlReportRegressionAnalysis, emlReportNormalityAnalysis, emlReportPairedComparison, emlReportTwoWayOmega, emlReportTwoWayAnova, emlReportTwoWayEMM, emlReportTwoWaySimpleEffects, emlReportTwoWayPostHoc, emlReportAnovaHeteroscedastic

## Stats: Analysis Dispatchers (58)
emlRunTwoGroupAnalysis, emlRunAnovaAnalysis, emlRecordAnova, emlRunKruskalWallisAnalysis, emlRunPairwiseAnalysis, emlAdjustMethodDisplay, emlReportAlpha, emlPostHocCaution, emlEffectMatrixCaption, emlInlineP, emlSigMark, emlPadCell, emlReportPairwiseDescriptives, emlReportPairwiseComparison, emlRunTwoWayAnalysis, emlRunPairedAnalysis, emlRunCorrelationAnalysis, emlRunDescriptiveAnalysis, emlRunRegressionAnalysis, emlRunGroupedRegressionAnalysis, emlNormalityRecommendation, eml_normalityPress, emlRunNormalityAnalysis, emlRunReliabilityAnalysis, emlRunCategoricalAnalysis, emlRunProportionAnalysis, eml_completeCaseDisclosure, eml_rmCallStrings, eml_rmResolveMatrix, emlExtractConditionMatrix, emlFriedmanTest, emlGGEpsilon, emlRMAnovaTest, emlRunRepeatedMeasuresAnalysis, emlRunFriedmanAnalysis, emlRMPostHoc, emlDeclareOneWayAnovaResult, emlDeclareTukeyResult, emlDeclareAnovaEffectSizes, emlDeclareTwoGroupResult, emlDeclareTwoGroupEffects, emlDeclareKWResult, emlDeclareDunnResult, emlDeclarePairwiseResult, emlDeclareTwoWayResult, emlDeclareTwoWayEffects, emlDeclarePairedResult, emlDeclarePairedEffects, emlDeclareCorrelationResult, emlDeclareRegressionResult, emlCSVAddDescriptiveRow, emlDeclareNormalityResult, emlDeclareRMResult, emlDeclarePostHoc, emlDeclareFriedmanResult, emlDeclareReliabilityResult, emlDeclareCategoricalResult, emlDeclareProportionResult

## Graphs: Core (91)
emlSetPanelOrigin, emlResetDrawnExtent, emlExpandDrawnExtent, emlBeginPanel, emlPitchArgsFAC, emlSetPanelViewport, emlInitializeDrawingDefaults, emlSetAdaptiveTheme, emlSetColorPalette, emlOptimizePaletteContrast, emlSetPatternScale, emlPointInFrame, emlResetClipCount, emlRegisterCollisionPoints, emlPatternSetup, emlParseRGB, emlMarkInk, emlPaintHatchRow, emlPaintDotRow, emlScreenSetup, emlPaintScreenRect, emlPaintAlphaBox, emlPadDataRange, emlComputeAxisRange, emlComputeNiceStep, emlTickPrecision, emlTickLabelWidth, emlDrawAxisNameLeft, emlDrawGridlines, emlDrawHorizontalGridlines, emlDrawVerticalGridlines, emlDrawInnerBoxIf, emlExpandAxisControls, emlLineStyleName, emlApplyLineStyle, emlResetLineStyle, emlPrimaryLineStyle, emlSecondAxisScope, emlSecondAxisGate, emlSecondAxisRequest, emlSecondAxisResolve, emlDrawAlignedMarksLeft, emlDrawAlignedMarksRight, emlDrawAxisNameRight, emlDrawAlignedMarksBottom, emlDrawTitle, emlDrawAxes, emlEnsureLabelTables, emlClearLabelOverrides, emlSetLabelOverride, emlLookupLabelOverride, emlLookupLabelToken, emlFormatLabelTokens, emlCapitalizeLabel, emlDeriveAxisLabel, emlCommonMeasureLabel, emlPaintSmoothBand, emlDrawViolin, emlDrawBox, emlDrawMarker, emlSanitizeLabel, emlDrawJitteredPoints, emlAssertFullViewport, emlApplyChannelChoice, emlHandleStereo, emlCheckChannels, emlCheckPlausibility, emlDropStaleChannelSounds, emlGraphsChannelGate, emlEllipsizeToWidth, emlMeasureLegendPanel, emlDrawLegendPanel, emlDrawLegend, emlCheckNumericColumn, emlDescribeFilterNumericColumns, emlInitAlphaSprites, emlLineTreeColumns, emlLineTreeRepeats, emlSetAlphaDotGeometry, emlDrawAlphaDot, emlDrawAlphaRect, emlLightenColor, emlFitCategoricalLabels, emlExtractUniqueValues, emlMeasureCategoricalLabels, emlEnsureCategoricalLabels, emlMeasureGraphLayout, emlDrawCategoricalXAxis, emlMeasureBarData, emlEnsureBarData, emlConvertForGraph

## Graphs: Draw (20)
emlDiscloseBegin, emlDisclose, emlDiscloseClipped, emlDiscloseEnd, emlDrawColumnIsClean, emlDrawF0Contour, emlDrawWaveform, emlDrawSpectrum, emlDrawLTAS, emlDrawTimeSeries, emlDrawTimeSeriesCI, emlDrawSpaghettiPlot, emlDrawBarChart, emlDrawViolinPlot, emlRecordViolin, emlDrawScatterPlot, emlDrawBoxPlot, emlDrawHistogram, emlDrawGroupedViolin, emlDrawGroupedBoxPlot

## Graphs: Annotation & Bridges (28)
emlClearAnnotations, emlFormatStars, emlFormatAnnotLabel, emlStackBrackets, emlDrawBracket, emlDrawBracketCaption, emlDrawAnnotation, emlDrawAnnotations, emlDrawRegressionLine, emlPlaceElements, emlComputeAnnotationHeadroom, emlOppositeCorner, emlSpaceCount, emlDrawAnnotationBlock, emlPlaceAnnotationBox, emlMeasureMatrixLayout, emlDrawMatrixPanel, emlBridgeStoreIdentity, emlStoreGroupMap, emlConsumeGroupResult, emlBridgeOmnibusLine, emlBridgeEffectPolicy, emlBridgeRenderAnnotations, emlBridgePairEffect, emlRunAnnotationComparison, emlBridgeCorrelation, emlGraphsReportBridgeIfNew, emlReportBridgeStats

## Scripts: Graphs Form & Workflow (45)
emlPickFromMultiple, emlConfigMenu, emlConfigFlag, emlLoadConfig, emlSaveConfig, emlGridModeStyle, emlGridModeToMenu, emlGridModeFromMenu, emlSeedGridMode, emlCommitGridMode, emlLegendPlacementStyle, emlLegendPlacementToMenu, emlLegendPlacementFromMenu, emlSeedLegendPlacement, emlCommitLegendPlacement, emlSeedAxisLabels, emlCommitAxisLabels, emlDetectContext, emlBuildFilteredMenu, emlComparisonMenuRows, emlComparisonFromMenu, emlComparisonToMenu, emlAdjustMethodName, emlGraphsCSVDefaultName, emlGraphsCSVRowAnalysis, emlGraphsIsPercentageColumn, emlGraphsColumnExtent, emlComposeGraphTitle, emlGraphsAxisPairRefusal, emlGraphsShowAxisRefusal, emlGraphsCheckAxisRanges, emlGraphsPitchRangeRefusal, emlGraphsPitchWindowCheck, emlGraphsShowPitchRefusal, emlGraphsCheckPitchRange, emlGraphsPublishAxisRequest, emlGraphsPublishSeriesPens, emlGraphsResetSeriesPens, emlGraphsStampAxisRequest, emlGraphsPreDispatchHeadroom, emlGraphsDispatchDraw, emlGraphsDrawWithLegendRoom, emlLegendHeadroomAfterDraw, emlGraphsPostDispatchAnnotations, emlGraphsWorkflow

## Scripts: Batch Processing (18)
emlBuildDateStamp, emlCheckStopSentinel, emlInitSentinel, emlSentinelIsOurs, emlResolveSentinelPath, emlWarnAboveHalfTop, emlWarnNearFloor, emlWarnNearCeiling, emlWarnNearSearchRange, emlAppendFailureRow, emlEnsureOutputFolder, emlStripTrailingSeparators, emlLastPathComponent, emlCheckInputFolder, emlReadChecked, emlAddFlag, emlNumberCell, emlInfoRow

## Vibrato (8)
emlVibratoAutoFilename, emlVibratoPitchSetup, emlVibratoDetectCycles, emlVibratoInsertHalfCycles, emlVibratoSmooth, emlVibratoFilter, emlVibratoJitter, emlVibratoSummary

## EGG: Electroglottogram (1)
emlEggCycleGuard

**Total: 645 procedures.**
