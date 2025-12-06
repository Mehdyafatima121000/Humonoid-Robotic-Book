---
phr_id: 022
title: Provided Code Snippets for Future Request
stage: misc
date_iso: 2025-12-06
surface: agent
model: gemini-1.5-pro
feature: none
branch: 001-physical-ai-book
user: user
command: |
  Here are some code snippets that might be relevant to my next request:
  ```
  class FeatureTransformer {

     private:
      // Number of output dimensions for one side
      static constexpr IndexType HalfDimensions = TransformedFeatureDimensions;

      #ifdef VECTOR
      static constexpr IndexType TileHeight = NumRegs * sizeof(vec_t) / 2;
      static constexpr IndexType PsqtTileHeight = NumPsqtRegs * sizeof(psqt_vec_t) / 4;
      static_assert(HalfDimensions % TileHeight == 0, "TileHeight must divide HalfDimensions");
      static_assert(PSQTBuckets % PsqtTileHeight == 0, "PsqtTileHeight must divide PSQTBuckets");
      #endif

     public:
      // Output type
      using OutputType = TransformedFeatureType;

      // Number of input/output dimensions
      static constexpr IndexType InputDimensions = FeatureSet::Dimensions;
      static constexpr IndexType OutputDimensions = HalfDimensions;

      // Size of forward propagation buffer
      static constexpr std::size_t BufferSize =
          OutputDimensions * sizeof(OutputType);

      // Hash value embedded in the evaluation file
      static constexpr std::uint32_t get_hash_value() {
        return FeatureSet::HashValue ^ (OutputDimensions * 2);
      }

      // Read network parameters
      bool read_parameters(std::istream& stream) {

        read_little_endian<BiasType      >(stream, biases     , HalfDimensions                  );
        read_little_endian<WeightType    >(stream, weights    , HalfDimensions * InputDimensions);
        read_little_endian<PSQTWeightType>(stream, psqtWeights, PSQTBuckets    * InputDimensions);

        return !stream.fail();
      }

      // Write network parameters
      bool write_parameters(std::ostream& stream) const {

        write_little_endian<BiasType      >(stream, biases     , HalfDimensions                  );
        write_little_endian<WeightType    >(stream, weights    , HalfDimensions * InputDimensions);
        write_little_endian<PSQTWeightType>(stream, psqtWeights, PSQTBuckets    * InputDimensions);

        return !stream.fail();
      }

      // Convert input features
      std::int32_t transform(const Position& pos, OutputType* output, int bucket) const {
        update_accumulator<WHITE>(pos);
        update_accumulator<BLACK>(pos);

        const Color perspectives[2] = {pos.side_to_move(), ~pos.side_to_move()};
        const auto& accumulation = pos.state()->accumulator.accumulation;
        const auto& psqtAccumulation = pos.state()->accumulator.psqtAccumulation;

        const auto psqt = (
              psqtAccumulation[perspectives[0]][bucket]
            - psqtAccumulation[perspectives[1]][bucket]
          ) / 2;


        for (IndexType p = 0; p < 2; ++p)
        {
            const IndexType offset = (HalfDimensions / 2) * p;

  #if defined(VECTOR)

            constexpr IndexType OutputChunkSize = MaxChunkSize;
            static_assert((HalfDimensions / 2) % OutputChunkSize == 0);
            constexpr IndexType NumOutputChunks = HalfDimensions / 2 / OutputChunkSize;

            vec_t Zero = vec_zero();
            vec_t One = vec_set_16(127);

            const vec_t* in0 = reinterpret_cast<const vec_t*>(&(accumulation[perspectives[p]][0]));
            const vec_t* in1 = reinterpret_cast<const vec_t*>(&(accumulation[perspectives[p]][HalfDimensions / 2]));
                  vec_t* out = reinterpret_cast<      vec_t*>(output + offset);

            for (IndexType j = 0; j < NumOutputChunks; j += 1)
            {
                const vec_t sum0a = vec_max_16(vec_min_16(in0[j * 2 + 0], One), Zero);
                const vec_t sum0b = vec_max_16(vec_min_16(in0[j * 2 + 1], One), Zero);
                const vec_t sum1a = vec_max_16(vec_min_16(in1[j * 2 + 0], One), Zero);
                const vec_t sum1b = vec_max_16(vec_min_16(in1[j * 2 + 1], One), Zero);

                const vec_t pa = vec_mul_16(sum0a, sum1a);
                const vec_t pb = vec_mul_16(sum0b, sum1b);

                out[j] = vec_msb_pack_16(pa, pb);
            }

  #else

            for (IndexType j = 0; j < HalfDimensions / 2; ++j) {
                BiasType sum0 = accumulation[static_cast<int>(perspectives[p])][j + 0];
                BiasType sum1 = accumulation[static_cast<int>(perspectives[p])][j + HalfDimensions / 2];
                sum0 = std::max<int>(0, std::min<int>(127, sum0));
                sum1 = std::max<int>(0, std::min<int>(127, sum1));
                output[offset + j] = static_cast<OutputType>(sum0 * sum1 / 128);
            }

  #endif
        }

  #if defined(vec_cleanup)
        vec_cleanup();
  #endif

        return psqt;

     } // end of function transform()



     private:
      template<Color Perspective>
      void update_accumulator(const Position& pos) const {

        // The size must be enough to contain the largest possible update.
        // That might depend on the feature set and generally relies on the
        // feature set's update cost calculation to be correct and never
        // allow updates with more added/removed features than MaxActiveDimensions.

    #ifdef VECTOR
        // Gcc-10.2 unnecessarily spills AVX2 registers if this array
        // is defined in the VECTOR code below, once in each branch
        vec_t acc[NumRegs];
        psqt_vec_t psqt[NumPsqtRegs];
    #endif

        // Look for a usable accumulator of an earlier position. We keep track
        // of the estimated gain in terms of features to be added/subtracted.
        StateInfo *st = pos.state(), *next = nullptr;
        int gain = FeatureSet::refresh_cost(pos);
        while (st->previous && !st->accumulator.computed[Perspective])
        {
          // This governs when a full feature refresh is needed and how many
          // updates are better than just one full refresh.
          if (   FeatureSet::requires_refresh(st, Perspective)
              || (gain -= FeatureSet::update_cost(st) + 1) < 0)
            break;
          next = st;
          st = st->previous;
        }

        if (st->accumulator.computed[Perspective])
        {
          if (next == nullptr)
            return;

          // Update incrementally in two steps. First, we update the "next"
          // accumulator. Then, we update the current accumulator (pos.state()).

          // Gather all features to be updated.
          const Square ksq = pos.square<KING>(Perspective);
          FeatureSet::IndexList removed[2], added[2];
          FeatureSet::append_changed_indices<Perspective>(
            ksq, next->dirtyPiece, removed[0], added[0]);
          for (StateInfo *st2 = pos.state(); st2 != next; st2 = st2->previous)
            FeatureSet::append_changed_indices<Perspective>(
              ksq, st2->dirtyPiece, removed[1], added[1]);

          // Mark the accumulators as computed.
          next->accumulator.computed[Perspective] = true;
          pos.state()->accumulator.computed[Perspective] = true;

          // Now update the accumulators listed in states_to_update[], where the last element is a sentinel.
          StateInfo *states_to_update[3] =
            { next, next == pos.state() ? nullptr : pos.state(), nullptr };
    #ifdef VECTOR
          for (IndexType j = 0; j < HalfDimensions / TileHeight; ++j)
          {
            // Load accumulator
            auto accTile = reinterpret_cast<vec_t*>(
              &st->accumulator.accumulation[Perspective][j * TileHeight]);
            for (IndexType k = 0; k < NumRegs; ++k)
              acc[k] = vec_load(&accTile[k]);

            for (IndexType i = 0; states_to_update[i]; ++i)
            {
              // Difference calculation for the deactivated features
              for (const auto index : removed[i])
              {
                const IndexType offset = HalfDimensions * index + j * TileHeight;
                auto column = reinterpret_cast<const vec_t*>(&weights[offset]);
                for (IndexType k = 0; k < NumRegs; ++k)
                  acc[k] = vec_sub_16(acc[k], column[k]);
              }

              // Difference calculation for the activated features
              for (const auto index : added[i])
              {
                const IndexType offset = HalfDimensions * index + j * TileHeight;
                auto column = reinterpret_cast<const vec_t*>(&weights[offset]);
                for (IndexType k = 0; k < NumRegs; ++k)
                  acc[k] = vec_add_16(acc[k], column[k]);
              }

              // Store accumulator
              accTile = reinterpret_cast<vec_t*>(
                &states_to_update[i]->accumulator.accumulation[Perspective][j * TileHeight]);
              for (IndexType k = 0; k < NumRegs; ++k)
                vec_store(&accTile[k], acc[k]);
            }
          }

          for (IndexType j = 0; j < PSQTBuckets / PsqtTileHeight; ++j)
          {
            // Load accumulator
            auto accTilePsqt = reinterpret_cast<psqt_vec_t*>(
              &st->accumulator.psqtAccumulation[Perspective][j * PsqtTileHeight]);
            for (std::size_t k = 0; k < NumPsqtRegs; ++k)
              psqt[k] = vec_load_psqt(&accTilePsqt[k]);

            for (IndexType i = 0; states_to_update[i]; ++i)
            {
              // Difference calculation for the deactivated features
              for (const auto index : removed[i])
              {
                const IndexType offset = PSQTBuckets * index + j * PsqtTileHeight;
                auto columnPsqt = reinterpret_cast<const psqt_vec_t*>(&psqtWeights[offset]);
                for (std::size_t k = 0; k < NumPsqtRegs; ++k)
                  psqt[k] = vec_sub_psqt_32(psqt[k], columnPsqt[k]);
              }

              // Difference calculation for the activated features
              for (const auto index : added[i])
              {
                const IndexType offset = PSQTBuckets * index + j * PsqtTileHeight;
                auto columnPsqt = reinterpret_cast<const psqt_vec_t*>(&psqtWeights[offset]);
                for (std::size_t k = 0; k < NumPsqtRegs; ++k)
                  psqt[k] = vec_add_psqt_32(psqt[k], columnPsqt[k]);
              }

              // Store accumulator
              accTilePsqt = reinterpret_cast<psqt_vec_t*>(
                &states_to_update[i]->accumulator.psqtAccumulation[Perspective][j * PsqtTileHeight]);
              for (std::size_t k = 0; k < NumPsqtRegs; ++k)
                vec_store_psqt(&accTilePsqt[k], psqt[k]);
            }
          }

    #else
          for (IndexType i = 0; states_to_update[i]; ++i)
          {
            std::memcpy(states_to_update[i]->accumulator.accumulation[Perspective],
                st->accumulator.accumulation[Perspective],
                HalfDimensions * sizeof(BiasType));

            for (std::size_t k = 0; k < PSQTBuckets; ++k)
              states_to_update[i]->accumulator.psqtAccumulation[Perspective][k] = st->accumulator.psqtAccumulation[Perspective][k];

            st = states_to_update[i];

            // Difference calculation for the deactivated features
            for (const auto index : removed[i])
            {
              const IndexType offset = HalfDimensions * index;

              for (IndexType j = 0; j < HalfDimensions; ++j)
                st->accumulator.accumulation[Perspective][j] -= weights[offset + j];

              for (std::size_t k = 0; k < PSQTBuckets; ++k)
                st->accumulator.psqtAccumulation[Perspective][k] -= psqtWeights[index * PSQTBuckets + k];
            }

            // Difference calculation for the activated features
            for (const auto index : added[i])
            {
              const IndexType offset = HalfDimensions * index;

              for (IndexType j = 0; j < HalfDimensions; ++j)
                st->accumulator.accumulation[Perspective][j] += weights[offset + j];

              for (std::size_t k = 0; k < PSQTBuckets; ++k)
                st->accumulator.psqtAccumulation[Perspective][k] += psqtWeights[index * PSQTBuckets + k];
            }
          }
    #endif
        }
        else
        {
          // Refresh the accumulator
          auto& accumulator = pos.state()->accumulator;
          accumulator.computed[Perspective] = true;
          FeatureSet::IndexList active;
          FeatureSet::append_active_indices<Perspective>(pos, active);

    #ifdef VECTOR
          for (IndexType j = 0; j < HalfDimensions / TileHeight; ++j)
          {
            auto biasesTile = reinterpret_cast<const vec_t*>(
                &biases[j * TileHeight]);
            for (IndexType k = 0; k < NumRegs; ++k)
              acc[k] = biasesTile[k];

            for (const auto index : active)
            {
              const IndexType offset = HalfDimensions * index + j * TileHeight;
              auto column = reinterpret_cast<const vec_t*>(&weights[offset]);

              for (unsigned k = 0; k < NumRegs; ++k)
                acc[k] = vec_add_16(acc[k], column[k]);
            }

            auto accTile = reinterpret_cast<vec_t*>(
                &accumulator.accumulation[Perspective][j * TileHeight]);
            for (unsigned k = 0; k < NumRegs; k++)
              vec_store(&accTile[k], acc[k]);
          }

          for (IndexType j = 0; j < PSQTBuckets / PsqtTileHeight; ++j)
          {
            for (std::size_t k = 0; k < NumPsqtRegs; ++k)
              psqt[k] = vec_zero_psqt();

            for (const auto index : active)
            {
              const IndexType offset = PSQTBuckets * index + j * PsqtTileHeight;
              auto columnPsqt = reinterpret_cast<const psqt_vec_t*>(&psqtWeights[offset]);

              for (std::size_t k = 0; k < NumPsqtRegs; ++k)
                psqt[k] = vec_add_psqt_32(psqt[k], columnPsqt[k]);
            }

            auto accTilePsqt = reinterpret_cast<psqt_vec_t*>(
              &accumulator.psqtAccumulation[Perspective][j * PsqtTileHeight]);
            for (std::size_t k = 0; k < NumPsqtRegs; ++k)
              vec_store_psqt(&accTilePsqt[k], psqt[k]);
          }

    #else
          std::memcpy(accumulator.accumulation[Perspective], biases,
              HalfDimensions * sizeof(BiasType));

          for (std::size_t k = 0; k < PSQTBuckets; ++k)
            accumulator.psqtAccumulation[Perspective][k] = 0;

          for (const auto index : active)
          {
            const IndexType offset = HalfDimensions * index;

            for (IndexType j = 0; j < HalfDimensions; ++j)
              accumulator.accumulation[Perspective][j] += weights[offset + j];

            for (std::size_t k = 0; k < PSQTBuckets; ++k)
              accumulator.psqtAccumulation[Perspective][k] += psqtWeights[index * PSQTBuckets + k];
          }
    #endif
        }

    #if defined(USE_MMX)
        _mm_empty();
    #endif
      }

      alignas(CacheLineSize) BiasType biases[HalfDimensions];
      alignas(CacheLineSize) WeightType weights[HalfDimensions * InputDimensions];
      alignas(CacheLineSize) PSQTWeightType psqtWeights[InputDimensions * PSQTBuckets];
    }
  ```
  ```
  Features::Features()
      : allowComments_(true), strictRoot_(false),
        allowDroppedNullPlaceholders_(false), allowNumericKeys_(false) {}
  ```
  ```
  class OurFeatures {
  public:
    static OurFeatures all();
    bool allowComments_;
    bool strictRoot_;
    bool allowDroppedNullPlaceholders_;
    bool allowNumericKeys_;
    bool allowSingleQuotes_;
    bool failIfExtra_;
    bool rejectDupKeys_;
    bool allowSpecialFloats_;
    int stackLimit_;
  }
  ```
  ```
  def extract_features(
          self, source, mode=None, padding_mask=None, mask=False, remove_extra_tokens=True
      ):
          res = self.forward(
              source,
              mode=mode,
              padding_mask=padding_mask,
              mask=mask,
              features_only=True,
              remove_extra_tokens=remove_extra_tokens,
          )
          return res
  ```
  ```
  def extract_features(
          self,
          x,
          padding_mask=None,
          tgt_layer=None,
          min_layer=0,
      ):

          if padding_mask is not None:
              x[padding_mask] = 0

          x_conv = self.pos_conv(x.transpose(1, 2))
          x_conv = x_conv.transpose(1, 2)
          x = x + x_conv

          if not self.layer_norm_first:
              x = self.layer_norm(x)

          # pad to the sequence length dimension
          x, pad_length = utils.pad_to_multiple(
              x, self.required_seq_len_multiple, dim=-2, value=0
          )
          if pad_length > 0 and padding_mask is None:
              padding_mask = x.new_zeros((x.size(0), x.size(1)), dtype=torch.bool)
              padding_mask[:, -pad_length:] = True
          else:
              padding_mask, _ = utils.pad_to_multiple(
                  padding_mask, self.required_seq_len_multiple, dim=-1, value=True
              )
          x = F.dropout(x, p=self.dropout, training=self.training)

          # B x T x C -> T x B x C
          x = x.transpose(0, 1)

          layer_results = []
          r = None
          for i, layer in enumerate(self.layers):
              dropout_probability = np.random.random() if self.layerdrop > 0 else 1
              if not self.training or (dropout_probability > self.layerdrop):
                  x, (z, lr) = layer(x, self_attn_padding_mask=padding_mask)
                  if i >= min_layer:
                      layer_results.append((x, z, lr))
              if i == tgt_layer:
                  r = x
                  break

          if r is not None:
              x = r

          # T x B x C -> B x T x C
          x = x.transpose(0, 1)

          # undo paddding
          if pad_length > 0:
              x = x[:, :-pad_length]

              def undo_pad(a, b, c):
                  return (
                      a[:-pad_length],
                      b[:-pad_length] if b is not None else b,
                      c[:-pad_length],
                  )

              layer_results = [undo_pad(*u) for u in layer_results]

          return x, layer_results
  ```
  ```
  bool
  OurReader::addError(const JSONCPP_STRING& message, Token& token, Location extra) {
    ErrorInfo info;
    info.token_ = token;
    info.message_ = message;
    info.extra_ = extra;
    errors_.push_back(info);
    return false;
  }
  ```
  ```
  bool
  Reader::parse(const std::string& document, Value& root, bool collectComments) {
    document_.assign(document.begin(), document.end());
    const char* begin = document_.c_str();
    const char* end = begin + document_.length();
    return parse(begin, end, root, collectComments);
  }
  ```
  ```
  bool
  Reader::addError(const JSONCPP_STRING& message, Token& token, Location extra) {
    ErrorInfo info;
    info.token_ = token;
    info.message_ = message;
    info.extra_ = extra;
    errors_.push_back(info);
    return false;
  }
  ```
  ```
  def add_description(self, description: str) -> None:
          self.add_string(Keys.General.DESCRIPTION, description)
  ```
  ```
  def describe_function(
          maze: np.ndarray,
          cur_position: Tuple[int, int] = None,
          goal_position: Tuple[int, int] = None,
          init_position: Tuple[int, int] = None,
          move_history: List[str] = None,
      ):
          return describe_observation(
              maze,
              cur_position,
              goal_position,
              init_position,
              display_position,
              display_init_position,
          )
  ```
  ```
  [Title] : Heading
  This file defines a template for submitting feature requests. It guides users to describe the desired feature, its functionality, and provide examples. It also prompts users to check existing documentation and issues before submitting. The template is structured to collect essential information for a feature request. It includes fields for the title, labels, and assignees. Crucially, it prompts users to consult the 'Agents SDK docs' and search for existing issues to avoid duplicates. The main body of the request focuses on a detailed description of the feature, its proposed implementation, and supporting examples. This structured approach ensures clarity and completeness for project maintainers reviewing new feature proposals.
  ```
  ```
  class Page(Enum):
      DESC = "description"
      FEATURES = "features"
      ITEM_PAGE = "item_page"
      RESULTS = "results"
      REVIEWS = "reviews"
      SEARCH = "search"
      SUB_PAGE = "item_sub_page"
  ```
  ```
  class Usage:
      requests: int = 0
      """Total requests made to the LLM API."""

      input_tokens: int = 0
      """Total input tokens sent, across all requests."""

      input_tokens_details: InputTokensDetails = field(
          default_factory=lambda: InputTokensDetails(cached_tokens=0)
      )
      """Details about the input tokens, matching responses API usage details."""
      output_tokens: int = 0
      """Total output tokens received, across all requests."""

      output_tokens_details: OutputTokensDetails = field(
          default_factory=lambda: OutputTokensDetails(reasoning_tokens=0)
      )
      """Details about the output tokens, matching responses API usage details."""

      total_tokens: int = 0
      """Total tokens sent and received, across all requests."""

      def add(self, other: "Usage") -> None:
          self.requests += other.requests if other.requests else 0
          self.input_tokens += other.input_tokens if other.input_tokens else 0
          self.output_tokens += other.output_tokens if other.output_tokens else 0
          self.total_tokens += other.total_tokens if other.total_tokens else 0
          self.input_tokens_details = InputTokensDetails(
              cached_tokens=self.input_tokens_details.cached_tokens
              + other.input_tokens_details.cached_tokens
          )

          self.output_tokens_details = OutputTokensDetails(
              reasoning_tokens=self.output_tokens_details.reasoning_tokens
              + other.output_tokens_details.reasoning_tokens
          )
  ```
  ```
  usage => {
                  totalPromptTokens += usage.prompt_tokens || 0;
                  totalCompletionTokens += usage.completion_tokens || 0;
                  totalCalls += usage.calls || 0;
                  if (model === 'Unknown') {
                      model = usage.model || 'Unknown';
                  }
              }
  ```
  ```
  interface MetaData {
    description: string;
    name: string;
  }
  ```
  ```
  [Title] : Heading
  name: Feature request about: Suggest an idea for this project title: '' labels: '' assignees: ''** Please make sure you read the contribution guide and file the issues in the right place. ** Contribution guide.Is your feature request related to a problem? Please describe. A clear and concise description of what the problem is. Ex. I'm always frustrated when [...]Describe the solution you'd like A clear and concise description of what you want to happen.Describe alternatives you've considered A clear and concise description of any alternative solutions or features you've considered.Additional context Add any other context or screenshots about the feature request here.
  ```
  ```
  [Title] : Heading

  [Section] : Describe the feature you'd like and why
  A clear and concise description of what you want to happen.
  ```
