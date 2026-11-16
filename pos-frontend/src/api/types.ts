import { z } from "zod";

export const ItemSchema = z.object({
  item_id: z.string(),
  name: z.string(),
  price: z.number(),
  default_quantity: z.number().int(),
});
export type Item = z.infer<typeof ItemSchema>;

export const CartLineItemSchema = z.object({
  item_id: z.string(),
  name: z.string(),
  price: z.number(),
  quantity: z.number().int(),
  line_total: z.number(),
});
export type CartLineItem = z.infer<typeof CartLineItemSchema>;

export const CartStateSchema = z.object({
  line_items: z.array(CartLineItemSchema),
  grand_total: z.number(),
});
export type CartState = z.infer<typeof CartStateSchema>;

export const BillItemSchema = CartLineItemSchema;
export type BillItem = z.infer<typeof BillItemSchema>;

export const BillSchema = z.object({
  bill_number: z.number().int(),
  date_time: z.string(),
  items: z.array(BillItemSchema),
  grand_total: z.number(),
  payment_status: z.literal("Paid"),
});
export type Bill = z.infer<typeof BillSchema>;

export const ApiErrorDetailSchema = z.object({
  error_code: z.string(),
  message: z.string(),
});
export type ApiErrorDetail = z.infer<typeof ApiErrorDetailSchema>;

export const EMPTY_CART_STATE: CartState = { line_items: [], grand_total: 0 };
