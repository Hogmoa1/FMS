export interface Operation {
    id: string;
    date: Date;
    type: string;
    product: string | null;
    amount: number | null;
    unit: string | null;
    n_total?: number | null;
    n_available?: number | null;
    p2o5?: number | null;
    k2o?: number | null;
    description: string | null;
    fieldName?: string | null;
    fieldId?: string;
}

export interface CropYear {
    id: string;
    year: number;
    mainCrop: string;
    catchCrop: string | null;
    variety: string | null;
    n_saldo_effect: number | null;
    ops: Operation[];
}

export interface Field {
    id: string;
    name: string | null;
    size: number;
    geometry: string | null;
    cropYears?: CropYear[];
}

export interface Farm {
    id: string;
    name: string;
    fields: Field[];
}
