export interface CropRule {
    minBreak: number;
    nEffect: number;
    standardYield: number;
}

export const CROP_RULES: Record<string, CropRule> = {
    'Winterweizen': { minBreak: 1, nEffect: 0, standardYield: 70 },
    'Sommerweizen': { minBreak: 1, nEffect: 0, standardYield: 60 },
    'Wintergerste': { minBreak: 1, nEffect: 0, standardYield: 65 },
    'Sommergerste': { minBreak: 1, nEffect: 0, standardYield: 55 },
    'Körnermais': { minBreak: 0, nEffect: -10, standardYield: 100 },
    'Silomais': { minBreak: 0, nEffect: -10, standardYield: 450 },
    'Winterraps': { minBreak: 3, nEffect: 20, standardYield: 35 },
    'Sojabohne': { minBreak: 3, nEffect: 40, standardYield: 30 },
    'Ackerbohne': { minBreak: 4, nEffect: 50, standardYield: 35 },
    'Zuckerrübe': { minBreak: 3, nEffect: 20, standardYield: 700 },
    'Kartoffel': { minBreak: 3, nEffect: 0, standardYield: 400 },
};

export const getCropRule = (cropName: string): CropRule | undefined => {
    return CROP_RULES[cropName] || Object.values(CROP_RULES).find(r => cropName.includes(Object.keys(CROP_RULES).find(k => k === cropName) || ''));
};
