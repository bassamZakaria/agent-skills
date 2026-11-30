# Composition recipes

Worked shapes for turning a cluster of near-identical files into one component. The examples use React, TypeScript, MUI and react-hook-form because that is where the pattern was first needed; the shapes carry to any component framework.

Contents:
1. List-section form (config + children slot)
2. Picker modal (slot for the varying control)
3. Editor wrapper (hook, not HOC)
4. Repeated block inside different files (small shared component)
5. Typing the seam (removing `as unknown as`)
6. Why not a higher-order component
7. When not to merge

## 1. List-section form: config + children slot

**Before**: `ProjectsForm`, `CountriesForm`, `DesignTypesForm`. Each renders the same shell, a disabled internal-name field, a list field and a "hidden item" message. They differ in nouns and limits; one has two extra text fields.

**After**:

```tsx
export enum ListSectionKind {
  PROJECT = 'PROJECT',
  COUNTRY = 'COUNTRY',
  DESIGN_TYPE = 'DESIGN_TYPE',
}

interface ListSectionConfig {
  internalName: string;
  noun: string;
  nounPlural: string;
  addButtonText: string;
  min: number;
  max: number;
  AddModal: ComponentType<AddItemsModalProps<ListItem>>;
}

export const LIST_SECTION_CONFIG: Record<ListSectionKind, ListSectionConfig> = {
  [ListSectionKind.PROJECT]: {internalName: 'Featured Projects', noun: 'project', nounPlural: 'projects', addButtonText: 'Add project', min: 1, max: 9, AddModal: AddProjectsModal},
  [ListSectionKind.COUNTRY]: {/* ... */},
  [ListSectionKind.DESIGN_TYPE]: {/* ... */},
};

interface ListSectionFormProps<TForm extends FieldValues> {
  kind: ListSectionKind;
  name: FieldArrayPath<TForm>;
  emptyValues: TForm;
  onSubmit: (data: TForm) => void;
  isLoading?: boolean;
  children?: ReactNode;
}

export const ListSectionForm = <TForm extends FieldValues>({kind, name, emptyValues, onSubmit, isLoading, children}: ListSectionFormProps<TForm>) => {
  const config = LIST_SECTION_CONFIG[kind];
  const {control, reset} = useFormContext<TForm>();
  return (
    <SectionEditorShell onSubmit={onSubmit} isLoading={isLoading} titleAction={<ClearAllButton onClear={() => reset(emptyValues)} />}>
      <InternalNameField value={config.internalName} />
      {children}
      <SectionListField control={control} name={name} title={capitalize(config.nounPlural)} max={config.max} min={config.min} AddModal={config.AddModal} hiddenItemMessage={<HiddenItemMessage noun={config.noun} />} />
    </SectionEditorShell>
  );
};
```

Each variant shrinks to its differences:

```tsx
export const DesignTypesForm = (props: FormProps) => (
  <ListSectionForm kind={ListSectionKind.DESIGN_TYPE} name="items" emptyValues={emptyCardCarouselForm()} {...props}>
    <BilingualTextFields enName="titleEn" arName="titleAr" />
    <BilingualTextFields enName="texts.subtitle.en" arName="texts.subtitle.ar" />
  </ListSectionForm>
);
```

What went where: nouns and limits are **data** (config). The two extra fields are **structure** (`children`). Had one variant needed a spinner while resolving names, that is **behaviour**: the variant calls its own hook and passes the result, for example `<ListSectionForm isResolving={isResolvingItems}>`, where `isResolving` is state every variant could have, not a flag naming one variant.

## 2. Picker modal: slot for the varying control

**Before**: `AddProjectModal`, `AddCountriesModal`, `AddDesignTypeModal`. Same dialog, same change detection, same max check; only the picker control, the title and the mapping on submit differ.

**After**: one modal owns the dialog, the form, the dirty and max logic; the picker is passed in.

```tsx
interface AddItemsModalProps<TItem extends {sfId: string}> {
  open: boolean;
  closeModal: () => void;
  onAdd: (items: TItem[]) => void;
  initialItems?: TItem[];
  maxItems?: number;
  title: string;
  submitLabel: string;
  renderPicker: (control: Control<{items?: TItem[]}>) => ReactNode;
  mapSelected?: (items: TItem[]) => TItem[];
}
```

`renderPicker` is a render prop because the picker needs the modal's `control`; when a slot needs nothing from the parent, prefer plain `children`. Variants become three-line wrappers, or disappear into the config from recipe 1.

If an existing modal is also used elsewhere with its old props, keep its export as a thin wrapper around the generic one so callers do not change.

## 3. Editor wrapper: hook, not HOC

**Before**: five `XEditor` files, each calling `useForm`, a back-navigation hook and the shared data hook with the same title mapping, then rendering `<FormProvider><XForm/></FormProvider>`.

**After**: lift the repeated wiring into a hook that sits on top of the existing data hook. The data hook stays as it is.

```tsx
export const useContentSectionEditor = <TForm extends SectionFormBase>({sectionType, emptyForm, dtoToForm, formToDto}: ContentSectionEditorArgs<TForm>) => {
  const methods = useForm<TForm>({mode: 'onChange', defaultValues: emptyForm()});
  const navigateBack = useBackNavigation();
  const {isLoading, isSaving, save} = useSectionEditor({sectionType, methods, dtoToForm, formToDto, onSaved: navigateBack /* shared title mapping here */});
  return {methods, navigateBack, save, isBusy: isLoading || isSaving};
};

export const CalloutEditor = () => {
  const {methods, navigateBack, save, isBusy} = useContentSectionEditor({sectionType: SectionType.CALLOUT, emptyForm: emptyCalloutForm, dtoToForm: toCalloutForm, formToDto: toContent});
  return (
    <FormProvider {...methods}>
      <CalloutForm onSubmit={save} isLoading={isBusy} navigateBack={navigateBack} />
    </FormProvider>
  );
};
```

The variants keep their own file because each renders a different form; only the wiring is shared.

## 4. Repeated block inside different files

When the scripts report a partial overlap (the same 12-line toggle row in four forms, the same dialog footer in nine modals), extract that block as a small component with the two or three values that vary as props. Check first whether the change already added a shared component for it that nothing uses: wiring up the unused one beats adding another.

## 5. Typing the seam

A cast at the point where a variant plugs into the shared component means the shared component lost a type parameter:

```tsx
AddModal={AddProjectModal as unknown as ComponentType<ModalProps>}
```

Give the shared component the item type and the cast goes away:

```tsx
interface SectionListFieldProps<TForm extends FieldValues, TItem> {
  AddModal: ComponentType<ModalProps<TItem[]>>;
  getItemTitle: (item: TItem) => string;
}
```

An explicit `getItemTitle` also replaces runtime guessing over `name ?? title ?? label`.

## 6. Why not a higher-order component

`withListSection(config)(Form)` looks compact and costs more than it saves:

- The wrapped component's props are whatever the wrapper decides, so generics (`TForm`) rarely survive and callers lose type checking.
- Extra elements for one variant have no place to go except another wrapper or a flag.
- Stack traces and devtools show anonymous wrappers; two HOCs on one component are hard to reason about.

A generic component with a config and a `children` slot gives the same reuse with none of these. Hooks cover the logic half. Recommend an HOC only when the codebase already standardises on one for that exact concern.

## 7. When not to merge

- The files look alike but serve different jobs that will change for different reasons.
- There are two small copies and no sign of a third.
- The merged component would need a prop per variant to switch behaviour (more than three or four such props means it is two components).
- The sameness is deliberate: tests, fixtures, generated code, route or registry tables.

Say which of these applies when dismissing a cluster.
